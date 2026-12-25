# Test coverage analysis: `ph`, against the 20 rows of PAGE.md

**How this was done.** I only read code and tests; nothing was built or run, so there are no pass/fail results here. Suspected bugs are inferred from the source and are marked as such.

I read:
- every test PAGE.md names
- the core source files
- the runner and its fakes
- many neighbouring tests

"No test" means I found none in those files or in text searches of `tests/workflows/*.wf`. I did not read every workflow in full.

Paths are under `~/Programming/agentic/intent-log/tmp/trials/work/pta-tests`.

## 1. Summary

Coverage is strong. The workflows drive a real daemon and real clients in ptys, and the runner checks layout and drawing invariants after every step. Most rows are proven by behaviour a user would see, often with error cases.

The main weaknesses are:

1. **Closing and stopping (rows 17, 18).** The tests cover a stubborn program only when it is the pane's direct program. For one started from a shell, the code appears to leave it running. This is a probable bug.
2. **Terminals without the kitty keyboard protocol (row 15).** The test terminal always says it supports the protocol, so that client path never runs end to end.
3. **Agents that die silently (row 4).** Both fakes emit a signal that a killed agent would not, so the code for this case could be removed unnoticed.

Several other apparent gaps are only citation gaps: a good test exists, but PAGE.md does not name it (section 4).

## 2. Critical Gaps (8-10)

### 2.1 A program that ignores hangup, started from a shell (rows 17, 18): 9/10

**Existing coverage**
- `f1c` closes panes whose direct program is `fake hupless`.
- `f1e` runs `kill-server` with a cooperative `sleep 60 &`.
- `p01` covers a direct `hupless` in a popup across a crash.
- None starts the stubborn program from a shell.

**Probable bug, not reproduced**
- In `src/core.rs`, `close_pane` (about line 807) sends SIGHUP to the pane leader's process group and adds the leader's pid to `dying`.
- `exited` (line 856) removes that entry as soon as the leader is reaped.
- The later SIGKILL, in the tick (line 565) or at shutdown (line 379), only covers entries still in `dying`.
- So if the shell exits on SIGHUP and its child ignores it, nothing kills the child. A job-control shell also puts the child in its own process group, which `kill_group` would not reach.

**Tests to add**
1. In a `/bin/sh` pane, start `$PH_FAKE hupless` in the foreground, record its pid, and close with `C-a x`. The pid must be gone within 3 s.
2. Do the same with `hupless &`.
3. Repeat both on an `@own` daemon with `ph kill-server`.
4. Run `kill-server` with `hupless` as the direct program. This uses the separate 500 ms shutdown path, which I found no workflow for.

**Regression prevented:** orphaned processes that keep running and holding ports or files after the user believes everything stopped. Row 18 promises to "leave nothing running".

### 2.2 No test terminal lacks the kitty protocol (row 15): 8/10

**Existing coverage**
- `tools/runner/src/bin/runner/term.rs:469` answers `\x1b[?u` for every terminal kind, so `probe()` in `src/client.rs` always finds kitty support.
- `i02` tests a lone Escape through a raw request, not a real client.
- `k05` sends plain bytes to a client that still negotiated kitty.
- `l02` covers the shader and palette.
- PAGE.md admits partial cover, but not that this branch never runs in a client.

**Test to add:** a runner kind such as `+plain` that does not answer `?u`. Check that:
- Escape closes a popup
- `C-a` bindings, `C-h/j/k/l` and `M-1` work
- shift-enter sent as `\x1b[27;2;13~` reaches the program
- after detaching, the terminal received `\x1b[>4m`, not the kitty reset

**Failures it would catch:** Escape hanging or merging with the next key, dead shortcuts, or a shell left in a modified keyboard mode after exit.

### 2.3 An agent that dies without saying anything (row 4): 8/10

**Existing coverage**
- `w08` uses the fake's `die`, which prints a prompt mark (OSC 133;A).
- `j03` says it covers a shell with no mark, but the fake's `quit` sends an explicit status `clear` and also prints the mark.
- `j03` does prove that a wait reports `quit`. It does not isolate the state reset.

**What could break unnoticed:** the last step of `learn()` in `src/core/pane.rs`, `if left { ... set_status(id, "none", ...) }`. As I read it, removing that reset would leave both tests passing.

**Test to add:** in a `/bin/sh` pane, run `claude --session-id X`, then `say S work`. From another pane, `kill -9` the agent's own pid. Then `expect@5 S.state=none tab.1.mark=`.

**Regression prevented:** a crashed agent shown as "working" forever, which is exactly what the row promises against.

## 3. Important Improvements (5-7)

| Rating | Row | Gap | Test to add, and what it catches |
|---|---|---|---|
| 6 | 8 | `n05` never presses `C-i`. The key needs special handling because many terminals send it as Tab. `k01` tests it in the command palette, not for opening a session. `n04` covers the four placements by command, but asserts an actual resume only for `ccc-3`. | In the session finder, press `C-i` on a session. Expect a pane below, in the right folder, with `resumed <id>`. Catches a key that does nothing or opens in the wrong place. |
| 6 | 10 | I found no workflow that runs `ph read --history`. `f3a` and `f3b` use the socket, as PAGE.md says of `f3a`. | Flood a pane. `ph read p1` must lack the first line and `ph read p1 --history` must have it. Catches a flag that is dropped or misparsed. |
| 6 | 10 | Probable bug: `told()` in `src/main.rs:370` turns any text that parses as `u32` into a JSON number. Copying `007` would make `ph copied --json` return `7`. `j06` uses only non-numeric text. | Copy `007` and expect the string `"007"`. Catches corrupted ids, codes and zero-padded values for scripts. `ph read --json` shares the function. |
| 5 | 19 | For pane dividers, `d12` covers only `C-a Left Left`, and `f2e` covers Up and Down. `C-a Right` and the letters are tested only on the sidebar edge (`o04`). `o04` also covers the repeat window ending, but only inside the sidebar. | Resize a divider with `C-a Right` and `C-a h/j/k/l`. Wait 700 ms, press an arrow, and expect the program to receive it. Catches swapped directions and swallowed arrow keys. |
| 5 | 3 | `d12` and `k07` check `C-a C-a` only with a program using kitty keys (`\x1b[97;5u`). | Use a program that did not ask for kitty keys and expect byte `0x01`. Catches a broken "start of line" in ordinary shells. |
| 5 | 7 | I found no test for the one-minute burst window expiring, or for a shared notification surviving a restart. | Prefer extending the table test in `src/notify.rs` over a slow workflow. Catches notifications that stay merged or silent too long. |
| 5 | 14 | Restore is compared by pane names, sizes, positions and focus. Tab names, zoom and the active pane of background tabs are not in that comparison. | Name a tab, choose a non-first pane in a background tab, crash, then check both. Catches a partly lost workspace. |

**Optional (3-4):**
- copy mode `C-f` and `h`, `n` after a `/` search, and a search with no match
- refusing a split when the pane is too small
- `move-tab` with an out-of-range number
- moving or swapping a zoomed pane

## 4. Test Quality Issues

**"Nothing happened" checks that can pass too early.** `expect` succeeds at the first matching snapshot, so an unchanged value can match before the action takes effect. Examples:
- `f2d`: `C-a }` in a single-pane tab, followed by an unchanged layout
- `d09`: `WT.code=` straight after `phbg`
- `j03`: `L.code=` and `Z.code=`

First add a step with a visible effect that can only happen after the action was handled, then assert that nothing changed.

**Headers that promise more than the test does**
- `j03` claims a shell with no prompt mark (see 2.3).
- `a04` says `kill-server` removes notifications, but never does it. `a06` does test this.

**Rows whose Proof column undersells the tests**

| Row | Add | Why |
|---|---|---|
| 5 | `w15` | It checks `▲ 2 blocked`; `l13` and `d06` only show counts of 1. |
| 7 | `a06`, `a07`, `a08`, `a11` | Clearing on `kill-server`, notifying while attached, when a notification goes away, and end-of-turn rules. |
| 8 | `n03` | A session already running is shown, not started twice. |
| 11 | `c05`, `m01`, `m04` | Copy through OSC 52 to the terminal, and mouse selection. |
| 14 | `f2e`, `r01`, `r04`, `r06` | Uneven splits, and agent sessions resumed after one or two crashes. |
| 19 | `f2e` | Vertical resize keys. |

**One limit missing from the page.** Row 7's banners are written to a file in tests, so delivery by the real macOS helper is unproven. The row should say so, as rows 4, 6 and 8 do with "Fakes only".

## 5. Positive Observations

- **Realistic setup.** Tests use the real daemon, sockets, clients and ptys, and assert on what the user sees. They should survive refactoring well.
- **Strong automatic checks.** Each step checks pane sizes, overlaps, focus, and that the client's screen matches what was sent. Crashes and restarts also compare the layout.
- **A strict test language.** A missing key fails even under a negative match, and a malformed condition is a parse error, so typos do not pass silently.
- **An independent reference.** `c02` compares copied text with real tmux.
- **Processes checked, not just panes.** `f1c` and `j05` confirm that programs are gone, `f1e` tests signal delivery, and `f2a` shows a moved program still responds.
- **Good negative cases.** `f2d`, `j05`, `n03`, `n04` and `k07` cover refusals and error messages. `n04` includes a deleted worktree.
- **Right-sized unit testing.** The notification rules are a readable decision table in `src/notify.rs`.
- **Candour.** PAGE.md already states several limits, including `f3a` through the socket only, resize left only, and no recorded iTerm2 try.

## Suggested order

1. Write the 2.1 tests first; they should confirm or refute the probable orphan bug.
2. Add the killed-agent test (2.3), which needs no runner change.
3. Add the `007` test, which checks the other probable bug.
4. Add the `+plain` terminal kind (2.2), the only critical item that needs runner work.
5. Update PAGE.md's Proof column, which needs no new tests.

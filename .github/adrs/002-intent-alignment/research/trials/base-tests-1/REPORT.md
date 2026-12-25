## 1. Would the named tests fail if the feature broke?

Test files are in `tests/workflows` and named by their short name (`f2a:12` is line 12 of `f2a-move-pane.wf`). `wf.rs`, `term.rs`, `daemon.rs` and `tmuxref.rs` are in `tools/runner/src/bin/runner`, `phfake` is `tools/runner/src/bin/phfake/main.rs`.

| # | Feature | Answer | What decides it | What could break unnoticed |
|---|---|---|---|---|
| 1 | Move a pane, with its program | partly | `f2a:12,16,20` and `j05:51,53` check the layout after each way of moving. The only look at the program is `f2a:14`, "keys ready" and "got x". | The program. If a move started it again, the new one would also print "keys ready" and then "got x", so `f2a:14` passes. No pid or earlier output is compared. After a move to a new tab (`f2a:16`), `C-a !` (`f2a:20`) or `ph move-pane` (`j05:51-55`) the program is not looked at. |
| 2 | Reorder or close tabs | yes | `f2b:11,15,17`; `j05:50-51` for `ph move-tab`; `j05:65-68` for `ph close-tab`, where both programs must be gone | |
| 3 | Send `C-a` to a program | yes | `d12:42-43`: the program must print the `C-a` it got | |
| 4 | Trust the agent states | partly | Unknown, not idle: `d06:27`, `d16:27`. No logo for a shell: `d06:13,40`. Died: `w08:11-12`, `j03:16-17`. | A dead agent that stays "working" in a shell that prints no prompt mark. In `w08` the fake prints the mark itself as it "dies" (`phfake:481-483`). In `j03` the agent does not die: it quits and reports `clear` (`phfake:477-479`), which alone gives `S.state=none`. The code for a silent death (`src/core/pane.rs:614-616`) could stop clearing the state. |
| 5 | Know how many agents are blocked, failed or done | partly | `l13:17,20,22` and `d06:20,35`: kinds, order, colours, and agents in other tabs | The number. No count in either test is ever above 1, so a row that always says "1" (`src/draw.rs:1062`) passes. |
| 6 | Sidebar by project or by tab | yes | `o07:20` (a worktree under its repository), `o07:34,41,44` (Enter and click), `o14:13,15` (Tab) | Small: `ph look group=tabs` itself is never run, only `group=projects` (`o07:49`) and a wrong value (`o07:65`). |
| 7 | Not be flooded | yes | `a03:17-25` (one per pane, then one shared), `a04:21` (old news is not sent) | Small: the end of the minute is never reached, so sharing could go on for longer. What is checked is the file of a dry run (`daemon.rs:223`), not what macOS shows. |
| 8 | Go on with a session | partly | `n04:22-32` for `ph open`, `n05:38-39` for `C-s`, `n05:49-50` for Enter | **Keys:** `C-i` is never pressed. `C-o` is only tried where it must refuse (`n05:69-70`). Enter is pressed on a project, not on a session. **Place:** `n04:25,27` and `n05:39` check the order of panes and not their position, so right and below could be swapped. **Going on:** only `--here` sees the agent resumed (`n04:32`). The others only find the command's text in the pane, so it could be typed and never run. |
| 9 | Get the terminal's colours back | yes | `l03:7,11,15,19` (detach, SIGTERM, SIGHUP, daemon gone); `l14:8,12,14,16` (after `kill -9`) | |
| 10 | Read a pane, or what was copied | partly | `d09:17-18`, `j06:27-28` | `ph read --history`. `f3a:9` asks the socket (`wf.rs:532-533`), as the page says. The command could ignore the option (`src/main.rs:231`); no test in the folder uses it. |
| 11 | Select and copy with vi keys | partly | `c02:14-66` against tmux; `v` and `y` in `c03:13-21` and `f5a:13-16`; `C-a PageUp` in `h02:13-14` | The system clipboard. All of these read ph's own buffer (`wf.rs:555-560`), none the clipboard write (`T.clip`). Copying could stop reaching other programs. `c05` checks that and is not named. |
| 12 | Search the history | partly | `/`: `c03:22-27`, `c02:47-50`. `?`, `n`, `N`: `c02:43-46,51-54` | `n` and `N` could do nothing. `c02:51` copies the matched word, which is "filler" on every line, so the text is equal wherever the cursor is. `?` could stop at the wrong match for the same reason ("foo" is there more than once, `c02:8,43`). |
| 13 | Leave and come back | yes | `d04:11-17` (detach, a killed client, the same screen cell by cell), `d21:14-17`, `d10:8-11` (window closed) | Small: after a closed window `d10:11` only sees that pane `p1` is listed, not what is in it. |
| 14 | Get the layout back after a crash or reboot | partly | `w07:14-16`, `r02:15-17`, `f2c:13-14`, `z01:22-25`; `wf.rs:641-656` compares tabs, sizes, places and focus | Coming back by typing `ph`, which is what the row says to do. The runner starts the daemon itself and passes `restore` (`daemon.rs:190-205,330`). `ph` has its own start, with its own file name and `restore` word (`src/client.rs:58`). Where these tests or others named on the page start it that way (`d10:4`, `d21:5`), nothing was saved. It could come up empty. |
| 15 | iTerm2, or no kitty keyboard | partly (very little) | `i02:21-22`: a lone Escape byte, sent to the socket. `l02:14`: a terminal without a name gets the tab bar. | Nearly every key. The test terminal always answers that it has the kitty protocol (`term.rs:469`), and keys with ctrl, `C-a` included, are always sent in kitty form (`wf.rs:332-336`), also in `k05:12-55`. ph could fail to understand the plain `C-a` byte, and so all its keys. |
| 16 | Split right or below, in the same folder | yes | `d02:9,12` (positions), `d12:11,13` (folder), `w02:12,14` (sizes the programs were told) | |
| 17 | Close a pane, even if the program won't quit | yes | `w05:18-19` (space and focus), `f1c:14-16` (a program that ignores the hangup must be gone) | |
| 18 | Stop a program; leave nothing running | partly | `ctrl-c`: `f1e:12-19`. `ph kill-server`: `f1e:24-31`, one `sleep` in the background | A program that ignores the hangup and lives on after `kill-server`. `f1e` stops only a `sleep`, which obeys. The forced kill on shutdown (`src/core.rs:376-381`) could be missing; `f1c` covers only closing a pane. |
| 19 | Resize a pane | partly | `d12:24-25` (left, repeated), `m02:10-17` (drag, both directions), `j05:41-44` (`ph resize` right and left) | `C-a` with Right, Up or Down, and `C-a` with any of `h j k l`. `ph resize up` and `down`: only the refusal of `down` is tried (`j05:45-46`). |
| 20 | Swap panes | yes | `f2d:14-23` (both keys, round the ends, output and focus kept), `f2d:24-27` (the command, both ways) | |

## 2. Is the `ref:` line true?

`wf.rs:74` says `ref:` names what the expected behaviour is checked against. Only the step `tmuxcopy` runs tmux (`wf.rs:580`, `tmuxref.rs:59`), and only `c02` uses it. For `own`, "true" means that the expected values are written in the test by the project.

| Test | `ref:` | True? | What the test does |
|---|---|---|---|
| `a03` | own | yes | fixed values |
| `a04` | own | yes | fixed values |
| `c02` | tmux | yes | runs tmux with the same keys and compares the copied text (`c02:12-14` and on). It uses Space and Enter, so `v` and `y` are not compared. |
| `c03` | own | yes | fixed values |
| `d02` | tmux | **no** | fixed sizes, colours and borders of ph (`d02:9-13`) |
| `d04` | tmux | **no** | compares ph with ph: the new client's screen with the killed one's (`d04:17`) |
| `d06` | own | yes | fixed values |
| `d09` | own | yes | fixed values |
| `d10` | own | yes | fixed values |
| `d12` | tmux | **no** | fixed values (`d12:11-45`); tab names after folders are ph's own (`d12:27`) |
| `d16` | tmux | **no** | fixed values; the wrap at the edge is said to be tmux's but is not compared (`d16:10-21`), names and logo are ph's own (`d16:23-27`) |
| `d21` | tmux | **no** | fixed text on ph's own screen (`d21:6-23`) |
| `f1c` | own | yes | fixed values, and a look at the process |
| `f1e` | tmux | **no** | fixed values and a look at the processes (`f1e:14-31`) |
| `f2a` | own | yes | fixed values |
| `f2b` | own | yes | fixed values |
| `f2c` | own | yes | fixed values |
| `f2d` | tmux | **no** | fixed pane orders (`f2d:15-27`); tmux's `swap-pane` is never run |
| `f3a` | own | yes | fixed values |
| `f5a` | own | yes | fixed values |
| `f5b` | own | yes | fixed values |
| `f5c` | own | yes | fixed values; its comment says tmux 3.4 copies the same (`f5c:3`), which the test does not check |
| `h02` | tmux | **no** | fixed values, among them ph's own text "COPY · 18/83 back · q leaves" (`h02:14`) |
| `i02` | tmux | **no** | fixed values for ph's own 5 s rule (`i02:13,19`) |
| `j03` | own | yes | fixed values |
| `j05` | own | yes | fixed values |
| `j06` | own | yes | fixed values |
| `k05` | own | yes | fixed values |
| `l02` | own | yes | fixed values |
| `l03` | own | yes | fixed values |
| `l13` | own | yes | fixed values |
| `l14` | own | yes | fixed values |
| `m02` | tmux | **no** | fixed sizes after a drag (`m02:11-17`) |
| `n04` | own | yes | fixed values |
| `n05` | own | yes | fixed values |
| `o07` | own | yes | fixed values |
| `o14` | own | yes | fixed values |
| `r02` | own | yes | fixed values, and the layout from before the restart |
| `w02` | tmux | **no** | fixed sizes for ph's own boxes, with a border on all four sides (`w02:10-18`) |
| `w05` | tmux | **no** | fixed sizes and focus (`w05:17,19`) |
| `w06` | tmux | **no** | the daemon compares its redraw with its own screen and reports "same" (`w06:13,17`, `wf.rs:485-493`, `src/screen.rs:134-140`) |
| `w07` | own | yes | fixed values, and the layout from before the crash |
| `w08` | own | yes | fixed values |
| `z01` | tmux | **no** | fixed values for a zoom that floats at nearly full size, which is ph's own design (`z01:15`) |

Of the 15 named tests that say `tmux`, 14 never run it. If ph differs from tmux there, and the fixed value has the same mistake, nothing fails.

## 3. The three worst gaps

1. **ph in a terminal without the kitty keyboard protocol (row 15).** No named test sends `C-a` the way such a terminal does. All of ph's keys could be dead in iTerm2 while every test passes. The test terminal needs a kind that does not answer the kitty question and sends plain bytes.
2. **Getting everything back by typing `ph` (row 14).** The named tests restore through the runner's own start command, never through the one `ph` uses. After a reboot `ph` could open an empty window. A test should stop a daemon that `ph` started, without `kill-server`, then run `ph` again and compare the layout.
3. **A moved pane keeps its program (row 1).** A move that started the program again would pass, and the user would lose a running agent. `f2a` should print something before each move and look for it after, as `f2d:12-17` does, or compare the pid.

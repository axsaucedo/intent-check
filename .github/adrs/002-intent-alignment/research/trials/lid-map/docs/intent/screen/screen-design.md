---
parent: high-level-design
prefix: SCREEN
---

# Screen

## Context and Design Philosophy

This is the part that opens when a person types `wtt` alone: every worktree in one list, with a key for each thing that can be done. It adds no power of its own. What changes something is the same command that a person could type.

Without a terminal on stdin there is no screen: a script that forgot the command gets the usage and exit code 2 (`src/main.rs:81-83`). The code is `src/screen.rs`.

## Keys

| Key | What it does | Asks first |
|---|---|---|
| `j` `k`, arrows, `C-j` `C-k` | move | |
| `enter` | leaves and goes to the worktree | |
| `/` | filters by a part of REPO/NAME or branch | |
| `d` | shows the diff with its patch | |
| `n` | types a name, then makes a worktree in the repository of the selected row | yes |
| `x` | removes, never with `--force` | yes |
| `l` | lands | yes |
| `c` | shows what a clean-up would take, in every repository | yes |
| `u` | brings main up to date in every repository | yes |
| `t` | shows the trash; `enter` there restores | yes |
| `?` | shows the keys | |
| `esc` | closes a panel, ends typing, clears the filter, or leaves | |
| `q` | closes a panel, or leaves | |
| `C-c` | leaves at once with exit code 130 | |

A question is answered by `y`. Any other key closes it, except for scrolling when it is long (`src/screen.rs:720-734`). What is pasted is text and never a command (`src/screen.rs:436`).

## Layout

```
╭─ wtt  / filter ────────── 5 worktrees  1 finished  12M on disk ─╮
│ ~/Programming/shop ───────────────────────────────────────────── │
│▌login   feat/login  squashed  12d  +2 -1  8K                    │
├─ login ──────────────────────────────────────────────────────────┤
│ ~/Programming/shop/.github/worktrees/login                      │
│ nothing is in the way of removing it                            │
╰─ enter goes there  d diff  n new  x remove … ── ◐ reading sizes ─╯
```

The details below the list need at least 16 lines (`src/screen.rs:840`). The foot shows only the keys that make sense now, as many as fit, and always `?` (`src/screen.rs:926`). In a narrow terminal whole columns give way, the least telling one first (`src/screen.rs:1010-1030`).

## Reading the list

Threads find out what there is to know and tell the one that draws (`read`, `src/screen.rs:323`). Names come first, then the facts about each worktree, and sizes last, and keys work meanwhile. Each reading has a number, and whoever works for an older one stops.

The list is read at the start, after each command that changed something, after `c`, and when the selected worktree turns out to be gone. Old answers stay until new ones are there.

## Running commands

The screen starts its own program again with `--json` and reads the answer (`command`, `src/screen.rs:360`). Only one change runs at a time.

A gate keeps the screen's own programs apart from the question which programs are in a worktree. Otherwise its own git or du would look like something in the way (`src/screen.rs:38-40`).

Who leaves with `q` while something changes waits for its end. `C-c` or a signal stops the running command, which can be ended later as after any kill (`src/screen.rs:414-419, 272-280`).

## The terminal

It draws on the terminal behind stdin and not on stdout, which gets only the chosen path, so that the zsh function can go there (`src/screen.rs:32, 237`). However it ends, also by a panic or a signal, the terminal is given back as it was (`src/screen.rs:287-320`).

Only cells that changed are written, and nothing while nothing moves (`changes`, `src/screen.rs:1290`). The selection, panels and numbers move to their place in 200 ms, while the state changes at once, so no key waits (`src/screen.rs:164-196`). With `NO_COLOR` there is neither colour nor motion.

## Decisions & Alternatives

| Decision | Chosen | Alternatives Considered | Rationale |
|----------|--------|------------------------|-----------|
| How changes are made | The own program as a child, with `--json` | Calls in the process | [inferred] The screen then does exactly what the command does, and a kill is as harmless as there |
| Where it draws | The terminal of stdin | stdout | stdout gets only the chosen path (`src/screen.rs:32`) |
| Drawing | Its own canvas on crossterm's input | A widget library | [inferred] Exact colours for ph's shader, and few dependencies |
| `--force` | Not offered | A second question | [inferred] Losing the guard takes a typed command |
| Size of the terminal | Asked before each drawing | A signal | Whoever changes the size may tell nobody (`src/screen.rs:420`) |

## Open Questions & Future Decisions

### Deferred
1. No key reads the list again. Work that agents do meanwhile shows only after a change made from the screen, after `c`, or after a restart. Is that meant?
2. A refusal in the screen does not mention `--force`, though a typed `wtt remove` does. Is a person meant to find it?
3. `n` uses the repository of the selected row, and only with an empty list that of the current folder. Nothing on the list says so; the question that follows does.
4. The screen calls private functions of `main.rs` (`read_repos`, `trees`, `registered`) for its list, but starts a child process for all else. The first are internals of `list`.
5. Main checkouts are never on the screen, and there is no key for `--all`.
6. A diff whose commit is shorter than ten letters makes the program panic (`src/main.rs:485`). git never gives one; check `screen_leaves` uses it to provoke a panic.

## Relies on

- [inferred] The rows are the linked worktrees that the search finds, and the filter matches as `go` does (`list` § Finding repositories, § Naming a worktree, LIST-FIND-001, LIST-GO-002). Pinned by `screen_filter` in `check/screen.py`.
- [inferred] Enter hands its path to the zsh function (`list` § Going there, LIST-GO-006). Pinned by `screen_shell` in `check/screen.py`.
- [inferred] State, numbers and reasons in a row are those judged there (`state` § What finished means, § What is in the way, STATE-FIN-001, STATE-WAY-001). Pinned by `screen_facts` and `screen_detail` in `check/screen.py`.
- [inferred] `d` shows the answer of the command with its patch (`diff` § The answer, DIFF-009). Pinned by `screen_diff` in `check/screen.py`.
- [inferred] `n` and `u` run the commands and tell their results (`mainline` § Moving main, § New worktrees, MAIN-UPD-002, MAIN-NEW-001). Pinned by `screen_new` and `screen_update` in `check/screen.py`.
- [inferred] `l` runs the command, and does not count `commits` as in the way (`land` § What can land, LAND-001, LAND-004). Pinned by `screen_land` in `check/screen.py`.
- [inferred] `x`, `c` and `t` run the commands, and a kill in between can be ended later (`trash` § Removing, § Cleaning up, § Restoring, TRASH-REM-005, TRASH-CLEAN-001, TRASH-RES-001). Pinned by `screen_remove`, `screen_clean`, `screen_trash` and `screen_leaves_busy` in `check/screen.py`.
- [inferred] Colours, marks, cutting and `NO_COLOR` follow the shared look, and answers the shared JSON form (`command-line` § The look, § Answers for a script, CLI-LOOK-001 to CLI-LOOK-004, CLI-OUT-002). Pinned by `screen_look_ph`, `screen_look_outside`, `screen_look_meaning` and `screen_look_plain` in `check/screen.py`.

## References

- `src/screen.rs`
- Checks: `check/screen.py`; `check/picture.py` draws the screen as SVG for a person to judge
- Crates: `crossterm` for input, `libc`; `pyte` in the checks

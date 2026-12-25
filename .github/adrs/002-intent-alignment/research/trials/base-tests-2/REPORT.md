## 1. Would the named tests fail if the feature broke?

Files are in `tests/workflows` unless a path is given. Nothing was run; this is from reading.

| # | Feature | Answer | What decides it | What could break without being noticed |
|---|---|---|---|---|
| 1 | Move a pane, with its program | partly | `f2a-move-pane.wf:12,16,20` and `j05-arrange.wf:51-53` compare the layout. `f2a:14` is the only look at the program after a move | "With its program". A program started afresh by the move prints `keys ready` again and then `got x`, so `f2a:14` passes. No test compares the pid or older output. After `C-a !` only the layout is compared (`f2a:20`) |
| 2 | Reorder tabs, close a tab | yes | `f2b-reorder-tabs.wf:11,15`; the commands in `j05-arrange.wf:51` (`move-tab`) and `:66-68` (`close-tab`, both programs gone) | |
| 3 | Send ph's own keys to a program | partly | `d12-keys.wf:43` | The program there has asked for kitty keys and gets `ESC[97;5u`. A shell, which should get the byte `0x01`, is not tried |
| 4 | Trust the states | partly | Unknown, and no logo for a shell: `d06-states-drawn.wf:27`. Died: `w08-agent-dies.wf:12`, `j03-agent-quits.wf:17` | An agent that crashes in a shell that prints no prompt mark could stay "working". In `w08` the fake prints the mark as it dies, and in `j03` it reports `clear` itself as it quits (`tools/runner/src/bin/phfake/main.rs:483,479`) |
| 5 | Count the blocked, failed and done agents | partly | `l13-status-line.wf:17,20,22`, `d06-states-drawn.wf:20,35` | Counting. Every number compared is 1, so a row that always says 1 passes |
| 6 | Sidebar by project or by tab | partly | `o07-sidebar-groups.wf:20,34,41`, `o14-sidebar-tab.wf:13,15` | `ph look group=tabs`: neither test runs it, only `group=projects` (`o07:49`) and a wrong value (`o07:65`) |
| 7 | Not be flooded | partly | Sharing after 3: `a03-notify-many.wf:23,25`. Old news: `a04-notify-restart.wf:21` | One per pane: no test has a pane notify again while its first is up and looks at the banner; `a03:46-119` reads only the log. The minute: no test waits for it to pass, so sharing could go on for longer |
| 8 | Go on with a session | partly | `ph open` in all four places: `n04-open.wf:22,25,27,32`. `C-s`: `n05-finder.wf:39` | In the finder: `C-i` is never pressed, `C-o` is only tried where it must refuse (`n05:70`), and Enter is only tried on a project (`n05:50`), not on a session |
| 9 | Your terminal's colours come back | partly | `l03-shader-restored.wf:7,11,15,19`; after `kill -9`, `l14-palette-after-kill.wf:12` | "However ph ends": a panic of the client (a path of its own, `src/client.rs:454`), SIGINT, SIGQUIT and `ph kill-server` are not tried |
| 10 | Read a pane, its history, or what was copied | partly | `d09-agent-commands.wf:18`, `j06-send-keys.wf:28`, `f3a-history-read.wf:10,14` | The flag `--history` of `ph read`. `f3a` asks the socket (`tools/runner/src/bin/runner/wf.rs:533`), as the page says. No test in the folder runs the flag |
| 11 | Select and copy with tmux vi keys | partly | `c02-copy-keys-tmux.wf:14-42`, `c03-copy-drawn.wf:21`, `f5a-copy-line.wf:16`, `h02-scroll-keys-reattach.wf:14` | The copy reaching the system clipboard. All of them read ph's own buffer (`wf.rs:556`). `c05` reads what the terminal is sent, but the row does not name it |
| 12 | Search the history | partly | `/`: `c03-copy-drawn.wf:27`, `c02-copy-keys-tmux.wf:50`. `?`: `c02:46` | `n` and `N`. `c02:51` copies one word from the match it lands on, and that is "filler" at every match, so `c02:54` passes if both keys do nothing. The direction of `/` and `?` is not proven either: `foo` gives the same text at either match |
| 13 | Leave and come back | yes | `d04-reattach-identical.wf:17`, `d21-attach-session.wf:17`, `w06-reattach.wf:13,18`; closed window: `d10-selfstart.wf:11` | |
| 14 | Tabs, splits, zoom and focus after a crash | partly | `w07-crash-restore.wf:15-16`, `r02-restore-clean-stop.wf:16-17`, `f2c-move-then-crash.wf:14`, `z01-zoom.wf:23`; layout and focus also in `wf.rs:465-468` | The way the page gives, typing `ph`. The runner starts the daemon again itself and tells it to restore (`tools/runner/src/bin/runner/daemon.rs:330`). If `ph` stopped passing `restore` (`src/client.rs:58`), all four pass |
| 15 | iTerm2, or no kitty keyboard | partly | A lone Escape: `i02-input-never-ends.wf:22`. Drawing in cells with the palette untouched: `l02-shader-who.wf:14` | Every `C-a` key. The test terminal always answers that it has kitty keys (`tools/runner/src/bin/runner/term.rs:469`) and sends `C-a` in that form (`wf.rs:335`), also in `k05`. Nothing is tried as iTerm2 |
| 16 | Split right or below, in the same folder | yes | `d12-keys.wf:11,13` (folder), `d02-split-drawn.wf:9,12` (place and size) | |
| 17 | Close a pane, even a stubborn one | yes | `w05-close-focus.wf:17,19`, `f1c-close-ignores-hangup.wf:15-16` | |
| 18 | Stop a program, leave nothing running | partly | `ctrl-c`: `f1e-signals-reach-programs.wf:14,18`. Stop: `f1e:31` | A program that ignores the hangup when the server stops. `f1e` leaves only a plain `sleep`, and the kill at a stop is code of its own (`src/core.rs:377-381`), which `f1c` does not reach |
| 19 | Resize a pane | partly | `d12-keys.wf:25`, `m02-mouse-divider.wf:11,13,17`, `j05-arrange.wf:42,44` | `C-a` with right, up, down or `h/j/k/l`; `ph resize` up and down, where only the refusal is compared (`j05:46`) |
| 20 | Swap panes | yes | `f2d-swap-pane.wf:15,17,19,21,25,27` | |

## 2. Is the `ref:` line true?

The runner skips the line (`wf.rs:75`), so nothing enforces it. Only the step `tmuxcopy` asks tmux anything (`wf.rs:580`). "Own" is read as: the expected values are ph's own and written in the test.

| Test | `ref:` | True? | What the test does |
|---|---|---|---|
| `a03` | own | yes | written values |
| `a04` | own | yes | written values |
| `c02` | tmux | yes | Runs tmux with the same file and keys and compares the copied text (`c02:12-14`). Three limits: searches go to tmux as commands, not as typed keys (`tools/runner/src/bin/runner/tmuxref.rs:86-87`); a last newline is dropped (`:93`); it is whichever `tmux` is installed, not checked to be 3.4 (`:43`) |
| `c03` | own | yes | written values |
| `d02` | tmux | no | written sizes, places and colours of ph's own boxes (`d02:9-13`) |
| `d04` | tmux | no | compares ph's new screen with ph's earlier one (`d04:17`) |
| `d06` | own | yes | written values |
| `d09` | own | yes | written values |
| `d10` | own | yes | written values |
| `d12` | tmux | no | written values (`d12:11-45`) |
| `d16` | tmux | no | written values (`d16:11-27`); the agent's name and `unknown` are nothing tmux has |
| `d21` | tmux | no | written values (`d21:6-21`) |
| `f1c` | own | yes | written values |
| `f1e` | tmux | no | written words and process checks (`f1e:14,18,31`) |
| `f2a` | own | yes | written values |
| `f2b` | own | yes | written values |
| `f2c` | own | yes | written values, and ph's layout from before the crash |
| `f2d` | tmux | no | written values (`f2d:11-35`) |
| `f3a` | own | yes | written values |
| `f5a` | own | yes | written values |
| `f5b` | own | yes | written values |
| `f5c` | own | yes | written values; its comment says tmux 3.4 copies the same rows, which the test does not check |
| `h02` | tmux | no | written values (`h02:12-30`) |
| `i02` | tmux | no | written values (`i02:12-22`) |
| `j03` | own | yes | written values |
| `j05` | own | yes | written values |
| `j06` | own | yes | written values |
| `k05` | own | yes | written values |
| `l02` | own | yes | written values |
| `l03` | own | yes | written values |
| `l13` | own | yes | written values |
| `l14` | own | yes | written values |
| `m02` | tmux | no | written sizes (`m02:9-17`) |
| `n04` | own | yes | written values |
| `n05` | own | yes | written values |
| `o07` | own | yes | written values |
| `o14` | own | yes | written values |
| `r02` | own | yes | written values, and ph's layout from before the stop |
| `w02` | tmux | no | written sizes and places of ph's own boxes (`w02:10-18`) |
| `w05` | tmux | no | written sizes and focus (`w05:9-19`) |
| `w06` | tmux | no | ph's own word that the screen is drawn the `same` (`w06:13,17`, `wf.rs:490`), and written text (`w06:18`) |
| `w07` | own | yes | written values, and ph's layout from before the crash |
| `w08` | own | yes | written values |
| `z01` | tmux | no | written values (`z01:13-31`); a zoom that floats at 110x23 is ph's own |

## 3. The three worst gaps

1. **Getting everything back by typing `ph` (row 14).** The runner restores the layout by its own start of the daemon. If `ph` itself started an empty one after a reboot, all the named tests would pass and you would lose your tabs, splits and agents.
2. **A terminal without kitty keys, iTerm2 among them (row 15).** No test client is such a terminal. If `C-a` were not understood there, no split, tab or detach key would work, and no named test would fail.
3. **An agent that crashes silently (row 4).** Both fakes tell ph that they are gone, by a prompt mark or a report. In a shell without the mark, a crashed agent could show "working" for ever, which is what the row promises cannot happen.

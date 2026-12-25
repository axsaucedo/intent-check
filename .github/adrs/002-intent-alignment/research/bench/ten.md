# Ten intents of phactory, drawn at random (seed 20261225) from the 174 rows of its features page that name a test

| # | What you can do, and why | How | Proof |
|---|---|---|---|
| 1 | Move a pane, with its program, to a tab of its own or into another tab. | `C-a !`, `ph move-pane <pane> [<tab>]` | `f2a`, `f2c`, `j05` |
| 2 | Put the tabs in another order, or close one with all its panes. | `ph move-tab`, `ph close-tab` | `f2b`, `j05` |
| 3 | Send ph's own keys to a program. | `C-a C-a` for `C-a` | `d12` |
| 4 | Trust it: an agent that said nothing is unknown and never idle, a shell has no logo, and one that died isn't "working" any more. | automatic | `d06`, `d16`, `w08`, `j03`. Fakes only. |
| 5 | Know how many agents are blocked, failed, or done and not looked at, across all tabs. | the right of the bottom row | `l13`, `d06` |
| 6 | Have the sidebar's panes by project, whichever tab they are in, or by tab as in the tab row. A worktree counts as its repository. | Tab in the sidebar, or the switch over Settings by Enter or a click; `ph look group=tabs` | `o07`, `o14`. Fakes only. |
| 7 | Not be flooded. There is one per pane, the ones after 3 in a minute share one, and none is for old news after a restart. | automatic | `a03`, `a04` |
| 8 | Go on with a session, in its folder, in a new tab, beside or below your pane, or in its shell. | Enter, `C-s`, `C-i`, `C-o`; `ph open <id>` | `n04`, `n05`. Fakes only. |
| 9 | Have your terminal's own colours back however ph ends. After `kill -9` the next `ph` in that window does it. | automatic | `l03`, `l14` |
| 10 | Read a pane, with its history if you want it, or what was copied last. | `ph read <pane> [--history]`, `ph copied` | `d09`, `j06`. History: `f3a`, through the socket and not the command. |

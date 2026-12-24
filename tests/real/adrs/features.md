# Features

What you can do with ph today, why it is there, how, and what proves it. The other files in `adrs/` say how it is built. A change that adds, removes or changes a feature updates this file in the same change.

**Keys.** `C-a s` means ctrl+a, then s. `C-` is ctrl, `M-` is alt. Where a key also works without the prefix, both are given: "`C-a s` or `C-s`". `C-a ?` lists every key in ph itself.

**Proof.** Names like `d02` are workflows in `tests/workflows/`. A workflow runs the real `ph`, with stand-ins for the terminal, the agents and the editor around it.

- "Real:" says what was also tried with real Ghostty, Claude Code, Codex, Copilot or Neovim.
- "Fakes only" means a real agent, editor or terminal matters here, and no try with one is recorded.
- "You:" is what you said after trying it yourself, up to 24 December 2026. `TODO.md` has the list of what you have not formally accepted.
- `make shader-check` runs the Ghostty shader off screen and measures the picture. How it looks is still judged by eye.

**On this page:** [start, leave and come back](#start-leave-and-come-back), [tabs and panes](#tabs-and-panes), [move around](#move-around), [popups and zoom](#popups-and-zoom), [type and paste](#type-and-paste), [scroll, select and copy](#scroll-select-and-copy), [see what your agents do](#see-what-your-agents-do), [notifications](#notifications), [the palette and past sessions](#the-palette-and-past-sessions), [quick prompts and temporary work](#quick-prompts-and-temporary-work), [automations](#automations), [read files and see pictures](#read-files-and-see-pictures), [the look](#the-look), [set up ph](#set-up-ph), [commands, for you and for agents](#commands-for-you-and-for-agents), [speed](#speed), [not built](#not-built).

## Start, leave and come back

| What you can do, and why | How | Proof |
|---|---|---|
| Start working with one command, with nothing to set up first. | `ph` | `d10`, `d01`. Real: Ghostty. |
| Leave and come back with everything still running, so closing a window loses nothing. | `C-a d` or close the window, then `ph` | `d04`, `d10`, `d21`, `w06`. Real: Ghostty. You: works. |
| Get your tabs, splits, zoom and focus back after a crash or a reboot. | `ph` | `w07`, `r02`, `f2c`, `z01`. Real: the daemon killed. |
| Get each agent back in its own conversation, or begun again if nothing was said in it yet. | automatic | `r01`, `r02`, `r04`, `r06`, `r07`, `w07`. Real: Claude Code and Copilot. Codex was resumed for real, but not again since a fix for its second restore. |
| Get a shell in the right folder where anything else ran. An editor or a build doesn't come back. | automatic | `r01`, `r02`, `r03` |
| Resume agents through your own profile or function. | `~/.ph/resume.conf` | `r03`. Fakes only. |
| Attach from 2 windows at once. Both show the same tab. The layout has the size of the window that came or changed last, and the other shows its part of it. | `ph` in each | `d04`, `l12`, `l30` |
| Show one pane alone with no chrome, for the terminal's own tabs. It ends when the pane closes. | `ph attach <pane>` | `d15`, `d20`, `f4b`, `f4c` |
| Get your terminal back as it was, however the client ends. | automatic | `d11`, `l03` |
| Start afresh on purpose. Your settings stay. | `ph kill-server` | `d17`, `v02` |
| Never lose live panes to a second daemon, or a saved layout to a build that can't read it. | automatic; `~/.ph/daemon.log` says where such a layout is kept | `f7`, `f8`, `d33`, `r05` |
| Put a new build in the place of the one that runs and stay in your window: tabs, splits and folders come back, agents are resumed. Other programs and the scrollback go. | `make upgrade`, or `ph restart` alone | `d30`, `d31`, `d32`. Real: Ghostty, from the build of 24 December and from this one. |
| Be told when the running daemon is from another build, so that nothing behaves oddly. | automatic | No workflow. You met it on 24 December, and the message was right. |
| Use iTerm2, or a terminal without the kitty keyboard protocol. | `ph` | `i02`, `k05` and `l02` cover parts, with a test terminal. No try in iTerm2 is recorded. |
| Read the chrome without UTF-8. | `PH_ASCII=1`, or a locale that isn't UTF-8 | No workflow. |

## Tabs and panes

| What you can do, and why | How | Proof |
|---|---|---|
| Split to the right or below, in the folder you are in now. | `C-a s` or `C-s`, `C-a i` or `C-i` | `d02`, `d12`, `w02`, `k05`. Real: Ghostty. |
| Open a tab, in the folder you are in now. | `C-a c` | `d12` |
| Close a pane and give its space to its neighbour, even if the program won't quit. | `C-a x` | `w05`, `d12`, `f1c` |
| Leave a shell and have its pane go, whatever status the shell ends with. | `ctrl-d` or `exit` | `f1a`, `f1b`, `f1d` |
| See why a program you started by name failed. Its pane stays, marked with an error, and says how it ended. A clean exit closes it. | `ph new <program>` | `f1a`, `f1b`, `f1d` |
| Stop a program, and leave nothing running when you stop the server. | `ctrl-c`, `ph kill-server` | `f1e` |
| Resize a pane. | `C-a` and an arrow or `h/j/k/l`, which then repeats without `C-a`; drag the border; `ph resize` | `d12` (left only), `m02`, `j05`. Test terminal only. |
| Move a pane, with its program, to a tab of its own or into another tab. | `C-a !`, `ph move-pane <pane> [<tab>]` | `f2a`, `f2c`, `j05` |
| A pane changes places with the next pane of its tab, or the one before, going round at the ends, as in tmux. It keeps its program and the focus. | `C-a }`, `C-a {`, `ph swap-pane <pane> [--back]` | `f2d` |
| Put the tabs in another order, or close one with all its panes. | `ph move-tab`, `ph close-tab` | `f2b`, `j05` |
| Know a tab by a name that stays: the folder it was opened in. | automatic | `t01`, `t02`, `d16`, `d12`. You: names stay. |
| Name a tab yourself. Type over the old name, or press Tab to edit it. | `C-a ,`, `ph rename-tab <tab> <name>` | `t01`. You: works. |
| See which program is in front in each pane, on its border. | automatic | `d19` |
| Know which tab is in front from the window title, and hear a bell from any pane. | automatic | `d18` |
| Resize the window and have every pane and program follow, down to a tiny one. | resize it | `d05`, `w02`, `m03` |

## Move around

| What you can do, and why | How | Proof |
|---|---|---|
| Move between panes with your tmux keys, round at the window's edge, and through the sidebar if it is open. | `C-h/j/k/l`, or click a pane | `d12`, `d16`, `w03`, `o02`, `d08` |
| Use the same keys across Neovim's splits and ph's panes. | the same keys, after `ph setup --neovim` | `e01`, `s02`. Real: Neovim. You: works. |
| Go back to the pane you were in, in the same tab. | `C-\` | `e01` |
| Pick a tab. | `M-1`..`M-9`, `C-a 1`..`9`, `C-a n/p`, `C-PageUp/PageDown`, or click it | `d12`, `w12`; a click in `p03`, with a popup open |
| Go to the agent that has waited longest for you, then to the next. | `C-a N` or `C-n`, `ph focus --waiting` | `w15`, `w16`, `w01`, `w09`. Fakes only. You: "actually not good". It stays until we have thought of something better. |
| Look up any key by what it does, and press it from there. | `C-a ?` | `k02`, `k04` |
| Give the keys without `C-a` to a program, once or for good. | `C-a` and the key; `ph keys direct=off` | `k05` |

## Popups and zoom

| What you can do, and why | How | Proof |
|---|---|---|
| Give one pane nearly the whole tab for a moment. It floats over the others, so you see where the rest is. | `C-a z` or `C-Enter`, `ph zoom` | `z01` to `z03`, `j05`. You: floating is the one to keep. |
| Run something for a moment without a tab or a split, in a pane that floats and leaves everything under it as it was. | `ph popup [CMD]`; Escape, `C-a x` or a click outside closes it | `p01` to `p05`. You: fine as it is. |

An editor or fzf in a popup has its own use for Escape, so there Escape goes to the program. There is no key yet that opens an empty popup.

## Type and paste

| What you can do, and why | How | Proof |
|---|---|---|
| Send shift-enter and pastes to an agent in a split as in a bare terminal, so that a new line doesn't submit. | type or paste | `d03`, `w03`, `w04`. Real: Claude Code in Ghostty. You: works. |
| Paste over a slow connection, or something very long, without half of it being typed as keys. | paste | `i01`, `i02`, `i03`. Real: Claude Code and Codex, up to 2.3 MB with pauses up to 3 s. After a pause of more than 5 s the rest is still typed as keys. |
| Keep typing while a program isn't reading, and lose nothing. | type | `i04` |
| Send ph's own keys to a program. | `C-a C-a` for `C-a`, `C-a C-Enter` for ctrl-enter, and so on | `d12`, `k05`, `d03` |
| Have programs pick colours that match your terminal, and get one answer to each question they ask it. | automatic | `c01`, `w11`. Test terminal only. |
| See a program's colours as in a plain terminal, in empty space too. | automatic | `d23`. Real: Neovim, the same as in Ghostty and tmux cell for cell. |
| Never see an agent's screen half drawn, or something old left on it. | automatic | `d24`, `d28`. Fakes only. You saw one stale line on 24 December. It is open (row 56 of your review page). |
| Print a lot in view, or have a client that is stuck, without anything else slowing down. | automatic | `w14`, `w10`, `w13`, `f4a` |

## Scroll, select and copy

| What you can do, and why | How | Proof |
|---|---|---|
| Read a pane's history while new output arrives, without losing your place. | wheel; Escape, the bottom, or just typing goes back to live | `h01`, `h02`, `c04`, `m04` |
| Scroll with a trackpad so that the text follows your fingers. | swipe | `h03`. Real: Ghostty, with scroll events sent by script. You: scrolling is better. |
| Scroll a full-screen program that has no mouse support. | wheel, one arrow key a row | `h03` |
| Keep a long history per pane without the daemon growing for ever. | automatic, 48 MiB a pane; `PH_SCROLLBACK_BYTES` | `f3b` |
| Copy by selecting, without catching the neighbour pane and without ending up in a mode. | drag; double click a word, triple click a line | `m01`. Real: a drag in Ghostty, sent by script. You: works. |
| Copy from the history and stay where you were reading. Drag past the edge to select more. | scroll up, then drag | `m04` (past the top only). Real: as above. |
| Select and copy with your tmux vi keys. | `C-a [` or `C-a PageUp`, then `v`, `V`, `y` | `c02` (against real tmux), `c03`, `f5a`, `f5b`, `f5c`, `h02`. You: works. |
| Search the history. | `/`, `?`, `n`, `N` in copy mode | `c02`, `c03` |
| Paste what you copied anywhere on your Mac. | automatic on copy | `c05`. Real: Ghostty and the macOS clipboard. |
| Have what an editor or an agent copies on your clipboard too. A program can't read your clipboard. | automatic | `c06`. You: a yank in Neovim arrives. |
| Use the mouse inside programs that ask for it. | click, drag, wheel | `d08`, `m01`, `h02`. Fakes only. |

## See what your agents do

ph takes an agent's state from the agent itself and never guesses it from the screen. There are 6: idle, working, blocked (it asks you something), done, error and unknown.

| What you can do, and why | How | Proof |
|---|---|---|
| See which agents run in a tab and how each one is. Each is the logo of its tool in the colour of its state: grey idle, blue working, amber blocked, green done, red error, violet unknown. | look at the tab, the pane's title or any list | `d06`, `w01`, `l28`. Real: Claude Code idle, working and done; the pictures in Ghostty. Blocked, error and every Codex state: fakes only. You: "logos look good." |
| See the ones that need you most when a tab has more than 6. The rest are a number. | automatic | `l29` |
| Read what a blocked agent asks without going there. | the pane's title, or `ph ls` | `d06`. Fakes only. |
| Tell states apart by shape, and not only by colour. | titles always have the word; `ph look tools=off` for tabs too | `d06`, `l28` |
| Not miss a finished agent. Done stays marked until you have really looked. | automatic | `d07`, `w01` |
| See that Claude Code has replied and waits for you, although its subagents or background commands still run. | `ph setup --notify`, which adds 2 hooks to Claude Code's settings | `a11`, `s10`. Fakes only. |
| Trust it: an agent that said nothing is unknown and never idle, a shell has no logo, and one that died isn't "working" any more. | automatic | `d06`, `d16`, `w08`, `j03`. Fakes only. |
| Know how many agents are blocked, failed, or done and not looked at, across all tabs. | the right of the bottom row | `l13`, `d06` |
| See who waits, what each one asks and since when, beside the end of its screen, and go there. | `C-a w`, then Enter; type to filter | `o01`, `l23`. Fakes only. You: keep it. |
| Have the same list in view all the time. | `C-a g` or `C-m` opens it and closes it from inside; `C-h` and `C-l` go in and out; type to search | `o02`, `o03`, `k03`, `l23`. Fakes only. You: keep it. |
| Start something new, open your automations, a project, the settings or the list of keys from the sidebar, and see there how many automations are late or run now. | the fixed entries of the sidebar: `C-k`, `C-j` and Enter, a click, or `se` and Enter | `o05`, `o06` |
| Set the sidebar's width. | drag its edge, `C-a` and an arrow in it, or `ph look width=34` | `o04` |
| See who opened what. A pane is listed under the one whose command opened it, in whatever tab it is. | the sidebar, the overview, `parent` in `ph ls --json` | `j04`. Fakes only. |
| Know an agent by the name you gave it with its own `/rename`, a second later. | automatic, in every list | `k01`, `k03`. Real: Claude Code, Codex and Copilot, renamed while they ran, and after a restart. |
| Have the official logos in place of ph's own marks. | your files in `~/.ph/logos/`; `ph setup` says which | `l28`, `s08` |

## Notifications

A macOS notification when an agent waits for you, failed or finished. ph starts with only writing down what it would send, and sends nothing until you switch it on.

| What you can do, and why | How | Proof |
|---|---|---|
| Be told wherever you are, also at the agent's own pane: at once if it failed, after 2 s if it finished, after 6 s if it still waits for an answer. The notification says which tab and agent, how it is and what it wants. | `ph setup --notify --notifications`, or `ph notify mode=on` later | `a01`, `a02`, `a07`, `a08`, and the table of the rule at the end of `src/notify.rs`. Real: posted, replaced and taken away. You: "ok works". |
| Be told once when Claude Code has replied while work still runs behind it. The turns it starts by itself change that notification quietly. A question always alerts. | `ph setup --notify` | `a11`. Real: not yet. |
| Click a notification, or its button, and be at the pane, also after a restart and with a list open. The Ghostty window that has ph comes to the front. | click it; macOS asks once whether φactory may control Ghostty | `a04`, `a09`, `a10`, by running what the click runs. Real: not yet, you are the first to click. |
| Not be flooded. There is one per pane, the ones after 3 in a minute share one, and none is for old news after a restart. | automatic | `a03`, `a04` |
| See what was sent or would have been, and why the rest was not. | `ph notify log` | `a01` |
| Set it to your taste: how long an agent may wait first, and which ones make a sound. | `ph notify wait=10`, `sound=blocked` | `a02` |
| Get one notification and not two when a Claude Code hook of your own shows them too. | `ph setup --hook` | `s06`, with a throwaway `~/.claude` |
| Install the app that shows them, signed on your Mac. Without it notifications can't be switched on, and ph says so. | `ph setup --notify` | `a05`, `a06`, `s05`, with stand-ins for signing. You: built, signed and installed. |

## The palette and past sessions

One box finds everything. The first character you type says what it lists: nothing for panes and past sessions, `@` for agents, `/` for files, `>` for commands, `?` for keys.

| What you can do, and why | How | Proof |
|---|---|---|
| Get to any pane, agent, past session, file or command from one box, which leaves what is under it alone. | `C-a f` or `C-p` | `k01`, `k02`, `n05`. Fakes only. You: "Good". |
| Do something to the pane in front without knowing its key, and learn the key by it. | then `>` | `k02`, `k04` |
| Open a file near the pane you are in with your editor, or put its name into what you type to an agent. | then `/`; Enter, or `C-o` for the name | `k01` |
| Leave only the agents of one project or one tool, in any list. | `@project=shop`, `@harness=codex` | `k01`, `k03` |
| Find a past session of Claude Code or Codex by words you typed in it, its title or its project. | the palette, or `ph find <words>` | `n01`, `n05`. Real: the index was made and timed on the real sessions. Copilot's past sessions are not in it. |
| See what a session was about before you open it, where it was started from and what came out of it. | the preview, or `ph show <id>` | `n01`, `n05`, `q08` |
| Go on with a session, in its folder, in a new tab, beside or below your pane, or in its shell. | Enter, `C-s`, `C-i`, `C-o`; `ph open <id>` | `n04`, `n05`. Fakes only. |
| Go to a session that already runs in a pane, and be told when it is open outside ph, so that it never runs twice. | the same | `n03`. Fakes only. |
| Search only this project, or also what agents ran by themselves. | `C-r`, `C-e`; `--project`, `--all` | `n01`, `n05` |
| Go to a project, from a list that nobody keeps. The folder that holds them all is first. It comes up at once with what was known, and a new project appears in the same picker a moment later. | `cdp`, after `ph setup --zshrc`; `C-t` in the palette opens a shell there | `n01`, `n05`, `n06`, `n07`, `n08`, `s02` |
| Have new sessions found at once. | automatic | `n02` |
| Keep what you typed private. Only you can read the index, and you can delete it. | `~/.ph/index/` | `n02` |

## Quick prompts and temporary work

| What you can do, and why | How | Proof |
|---|---|---|
| Ask something on the side at once and read the answer over what you are doing. | `C-a Space` or `C-Space`, type, Enter | `q01`, `q03`. Fakes only. You: "Yes this works." |
| Take it out of the popup once it is worth a place. Nothing is restarted. | `C-a s` or `C-s`, `C-a i` or `C-i`, `C-a c`, `C-a !` | `q02`, `q11`. Fakes only. |
| Run a command on the side in your own shell, in the folder you came from. The shell stays open, and with nothing typed you get only the shell. | `C-a Space` or `C-Space`, Tab, type, Enter | `q11`. Fakes only, but for a try with a plain zsh. You, 24 December 2026, when you asked for it: "tab would swap between shell and normal command". |
| Close a quick shell and be done: nothing is held, unless you picked the temporary folder for it. | `C-a x`, a click outside the popup, or `exit` | `q11` |
| Choose the agent. The box always opens on Claude Code, whichever you took last. | `C-t` in the box | `q09`. Fakes only. You, 24 December 2026: "default should be claude, agent. And then hitting ctrl something would alternate across the harnesses". |
| Run it in another folder: an agent in a real one in place of a temporary one, a shell in any other than the one you came from. | `C-o` in the box | `q10`, `q11` |
| Have your prompt reach the agent as you wrote it, whatever quotes, dollars and lines it has. Your own `claude` function picks the profile. | automatic | `q01`. Real: Claude Code and Codex, against a stand-in for their servers. Copilot: fakes only. |
| See which sessions are throwaways, also after a restart. | the pane's border, `ph ls`, `ph find --temporary` | `q04` |
| Throw one away by closing it. It is in no list any more, ours or the agent's. | `C-a x`, a click outside the popup, `ph close` | `q06`. Real: Claude Code and Codex, in folders of their own. |
| Undo that for 24 hours. | `ph tmp restore` | `q06`, `q07`. Real: as above, both resumed. |
| Keep a good one: it gets a name and a folder while it works, and you find it later. | `C-o` in the popup, `C-a K` in a pane, `ph keep` | `q05`. Real: the folder of a running Claude Code and of a running Codex moved, and both went on. |
| See what is temporary, left behind or still held, and clean up. | `ph tmp list`, `ph tmp clean` | `q07` |

## Automations

An agent or a command that ph starts by itself, at set times. ph is the clock; what a run may do is up to the agent's own settings. All of it is fakes only: no real agent, no real night's sleep and no run of hours has been tried.

| What you can do, and why | How | Proof |
|---|---|---|
| Have an agent do something every Saturday at 9, and be told in words when that is, so that a wrong time is seen at once. | `ph auto add deps-check --when "weekly sat 09:00" -c DIR PROMPT`, or ask any agent for it | `u01` |
| Watch a run and type in it, or not notice it at all: it takes neither your keys nor your screen. | the tab `auto` | `u02`, `u08`. Fakes only. |
| See at a glance what ran, how it went, what is next and what is overdue. | `ph auto`, `ph auto log NAME` | `u02`, `u03`, `u04` |
| Look through them all in one place: run, pause and remove with a key, go to a run that goes on, read what one did, and go on where its agent stopped. | `C-a a`, or `>automations` in the palette | `y01`, `y02`. Fakes only. |
| Read what a run did, and find its report and its numbers. | `ph auto log NAME RUN`, `~/.ph/auto/runs/` | `u02`, `u03` |
| Tell "nothing to do" from "failed", and wake no agent for nothing. | the job writes `$PH_RUN_DIR/outcome`; `--skip-if CMD` | `u03`, `u04` |
| Close the Mac when you like. What was due meanwhile runs once when it is awake, and you are told. | automatic | `u05`, with a clock that jumps. |
| Restart ph in the middle of a run. The agent goes on where it was. | automatic; `--resume no` | `u06`. Fakes only. |
| Keep an automation in a repository, beside the skill it runs. A commit changes it. | `ph auto add PATH/NAME.conf` | `u07` |
| Type a new one, or change one, and see what ph makes of the time while you type it. | `n` and `e` in `C-a a`; `ph auto add`, `ph auto edit NAME` | `y03` |
| Run it now, stop it for a while, change it, forget it. | `ph auto run`, `pause`, `resume`, `edit`, `rm` | `u01`, `u04`, `u07` |
| Let a long run finish: the Mac does not go to sleep by itself under it. | automatic | `u02` that it is asked for. Real: `caffeinate` came with a run and went with it. |

## Read files and see pictures

| What you can do, and why | How | Proof |
|---|---|---|
| See pictures that a program shows in its pane, and scroll them with the rest. Only from programs that place them by characters (the kitty protocol with `U=1`). | automatic, in Ghostty | `g01`, `g02`, `g03`. Real: Ghostty, with our own reader only. |
| Read a Markdown file as a page over what you are doing: real type, tables that fit, code in colour, pictures beside it. Search, follow links and go back, select with the mouse. | `ph view FILE`; `--split`, `--tab`, `--line N` | `g04`, and 2 pictures that `make test` compares. Real: Ghostty, by script; no real mouse. |
| Leave notes on what an agent wrote. It gets each with its line and the text it is about. | "open it for me to review"; the agent runs `ph view FILE --wait`; `c` in the page | `g05`. Fakes only. |
| Read code or a diff the same way. HTML and pictures open outside of ph. | `ph view src/x.rs`, `ph view --diff HEAD` | `g06`. Fakes only. |
| Print a page into the output, as `cat` would. It scrolls away and comes back, and what you copy from it is its text. | `ph view --print FILE`, or into it from a pipe | `g07`. Real: Ghostty. |

## The look

In Ghostty a shader draws lines, light and motion. In any other terminal plain cells show the same things in the same colours. `ph look` lists every setting and changes them while everything runs, in every window.

| What you can do, and why | How | Proof |
|---|---|---|
| See tabs, panes and states as light: a glowing line round the pane in front, colours that turn, light that travels to where you go. | `ph setup --ghostty` | `l01`, `l04`, `l10`, `make shader-check`. You: the borders are right. |
| See that an agent is at work: a light runs round its pane's line and over its logo. | automatic | `make shader-check`, `z03` |
| See everything you can set in one list, change it with a key and see what changes, and learn the command for it. | `C-a S`, or `>settings` in the palette | `y04`, `y05` |
| Have a complete look where there is no shader. | automatic, or `ph look shader=off` | `l02`, `l08`, `l15`, `d06` |
| Keep ph cheap when you have several windows. Only the one you are in moves, and the others update at most 4 times a second. | automatic | `l30`, `l32`. Real: measured in test windows of your size. |
| Let the colours rest on battery 5 s after you stop. On mains power they keep turning. The mark at the bottom right says which it is. | automatic; `ph look colours=always`, `active` or `off` | `l05`, `l20`, `l24`. You: works. |
| Get the new shader after an upgrade in the windows you have, with no key to press. | `ph restart`, or `ph` in the window; Ghostty 1.2 or later | `l33`. Real: Ghostty 1.4.0, twice. |
| Set the glow, the theme, and whether anything moves. Your settings outlive a restart and `ph kill-server`. | `ph look glow=high theme=ice motion=off` | `l06`, `l08`, `l18`, `v02` |
| Have more room round the text, or every row for your programs, which is the default. | `ph look pad=0`, `1` or `2` | `l17` |
| See where the cursor went by a smear, and sparks as you type. | automatic; `ph look cursor=plain` | `l25`, `make shader-check`. You: picked. |
| Have waves at the top right, livelier while agents work and warmer while one waits. | automatic; `ph look flow=off` | `l18`, `l19`, `l31`, `make shader-check`. You: picked. |
| Have your zsh prompt in the same neon, bright in the pane you are in and dim in the others. Any program can use the 2 colours. | `ph setup --zshrc` | `l21`, `l22`, `l27`, `make shader-check`. Real: powerlevel10k in Ghostty. You: looks right. |
| See what you select in the theme's colours, and a light that says it was copied. | drag, or copy mode | `l09`, `m01`, `c03` |
| Have your terminal's own colours back however ph ends. After `kill -9` the next `ph` in that window does it. | automatic | `l03`, `l14` |

## Set up ph

`ph setup` does everything ph needs outside itself. It says what it changes, and it can take all of it out again.

| What you can do, and why | How | Proof |
|---|---|---|
| Set up everything with one word, or by answering. | `ph setup`, or `ph setup minimal`, `standard` or `full` | `s02`, `s03`, `s05`, `l11`, with a throwaway home. You: installed with `full`. |
| Do the same again after an upgrade, without a question. | `ph setup --again` | `s05` |
| See what is set up, or take a piece out and have your file back as it was. | `ph setup --check`, `ph setup --undo [PIECE]` | `s02`, `s09`, `s10` |
| Have what ph adds to your `.zshrc` in a section of its own, in your file's style, before what starts tmux. | automatic | `s07`. Real: a copy of a 370-line file. |
| Tell Claude Code, Codex and Copilot that they are in ph. | `ph setup --agents` | `s09`. Real: 3 runs of a Sonnet that had only those lines. The 3 tools themselves: not yet. |
| Be told what is missing: a window with the shader of an older ph, a prompt that nothing loads, notifications without their app. | a popup or the bottom row when you attach | `l16`, `l26`, `s04` |
| Try a new build beside the ph you work in, with its own shader, prompt and tabs, in a Ghostty of its own. | `make dev-reinstall`, then `ph --dev`; `ph --dev ls` stays where you are | `v01`, `v03`. Real: Ghostty. You: "it looks better". |

## Commands, for you and for agents

The same commands work for you and for an agent in a pane, on any pane. Everything a key or the mouse does has a command. There are no permissions and no limits, by your decision.

| What you or an agent can do, and why | How | Proof |
|---|---|---|
| See the session as tabs that hold panes, or as a flat list for an agent. | `ph ls`, `ph ls --json` | `d22`, `d09` |
| Start something in a new tab, or right of or below any pane. From inside a pane it doesn't take your focus or your zoom. | `ph new [--right [PANE] \| --below [PANE]] [CMD]` | `d09`, `d17`, `d26`, `j01`, `s01` |
| Type into a pane, and press keys in it. | `ph send <pane> [TEXT] [--key KEY] [--enter]` | `d09`, `j06`, `s01`. Real: the first send to Codex typed the text but didn't submit it. |
| Wait for an agent, or for a text on the screen, on several panes at once. | `ph wait <pane>... [--all]` | `d09`, `d27`, `j02`, `s01` |
| Learn at once that nothing more will come, because the pane was closed, the agent quit or the program failed. | `ph wait` exits with 1 and says which | `j03` |
| Ask an agent something and get that answer, and not the one from before. | `ph send`, then `ph wait` | `j09`. Fakes only. |
| Read a pane, with its history if you want it, or what was copied last. | `ph read <pane> [--history]`, `ph copied` | `d09`, `j06`. History: `f3a`, through the socket and not the command. |
| Bring a pane or a tab to the front, move, zoom, resize or close it. | `ph focus`, `move`, `zoom`, `resize`, `close` | `j05`, `e01`, `s01` |
| Press any key of ph's own. | `ph press C-a w` | `j05` |
| Run a command in your shell beside the work, and leave the shell open for whoever goes on in it. | `ph quick --shell "make test"` | `q11` |
| Start a throwaway agent for a side task, and keep or discard it. | `ph quick`, `ph keep`, `ph close` | `q04`, `q05`, `q06` |
| Find and reopen past sessions. | `ph find --json`, `ph show`, `ph open` | `n01`, `n03`, `n04` |
| Look a command up without running it. | `ph help`, `ph COMMAND --help` | `j07` |
| Teach an agent all of this, from a text made from the commands themselves. | `ph skill` | `s01`, `j07`, `j08`. Real: a Sonnet with only this text did its small tasks right (`research/agent-skill-eval.md` in the design record). |
| Start ph from anywhere, an agent's pane too, without that shell's variables ending up in every pane. | automatic | `d25` |
| Let a program know it is in ph, and in which pane. | `PH_PANE`, `PH_SOCK` | `d13` |
| Look back at what was asked and what changed, with nothing you typed in it. | `~/.ph/log.jsonl` | `d14` |

## Speed

| What you can do, and why | How | Proof |
|---|---|---|
| Trust that ph stays fast as it grows. Attaching, opening a pane, the echo of a key, switching, scrolling, printing, memory and idle CPU are measured against tmux in the same run. | `make bench` | It fails on the limits you approved (`verification.md`), such as the echo of a key at 2 times tmux and 0.5 ms, and when something gets worse. |

## Not built

Decided or wanted, and not there. `TODO.md` has the details.

- Keys that move panes and tabs, beyond `C-a !`. The commands are there.
- A key that opens an empty popup. Today it is `ph popup`.
- Upgrading ph without stopping your programs. It is on a branch, and you decide after a week in ph.
- Usage across all providers.
- HTML as a page inside ph, and every program's Markdown drawn by itself. Tried or thought about, not decided.
- An agent that helps when the palette finds nothing.
- Runs that follow another run or are tried again, deleting old runs, and starting ph when you log in.
- Reaching you away from the desk, on your phone for example.
- A record of what goes wrong in ph itself, kept on your Mac only.
- Other machines.
- An event stream for agents, and exporting a session as a workflow: not for now.

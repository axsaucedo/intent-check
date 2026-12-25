# Screen specs

Prefix `SCREEN`. Design: [screen-design.md](screen-design.md). A check is named by its function in `check/`.

All checks here but `screen_script` need a pseudo terminal, which the sandbox of the mapping refused. `[x]` below rests on reading the code and the checks, not on a run.

## Opening and leaving

- [x] **SCREEN-RUN-001**: When `wtt` runs without arguments on a terminal, the system shall open the screen; if stdin is no terminal, it shall print the usage on stderr and exit with 2.
  - Evidence: `src/main.rs:81-83`; check `screen_script`
- [x] **SCREEN-RUN-002**: When the screen ends, by a key, a signal or a panic, the system shall leave the terminal as it was before.
  - Evidence: `src/screen.rs:287-320`; check `screen_leaves`
- [x] **SCREEN-RUN-003**: When a person presses enter on a worktree, the screen shall end with 0 and print only its path on stdout; when they leave in another way it shall print nothing.
  - Evidence: `src/screen.rs:281-284, 795-803`; checks `screen_enter`, `screen_leaves`, `screen_shell`
- [x] **SCREEN-RUN-004**: When the screen ends by Ctrl-C or a signal, the exit code shall be 128 and the number of the signal.
  - Evidence: `src/screen.rs:410-413, 663`; check `screen_leaves`
- [x] **SCREEN-RUN-005**: When a person leaves with `q` or escape while a change runs, the screen shall wait for its end; when they press Ctrl-C it shall stop that command and leave nothing running.
  - Evidence: `src/screen.rs:272-280, 414-419`; check `screen_leaves_busy`

## The list

- [x] **SCREEN-LIST-001**: When the screen opens, it shall show the names first, then the facts, and the sizes last, and take keys meanwhile.
  - Evidence: `src/screen.rs:323-357`; check `screen_names_first`
- [x] **SCREEN-LIST-002**: While a filter is typed, the screen shall show the worktrees that hold the text in REPO/NAME or branch in any case, and take letters as text and not as commands.
  - Evidence: `src/screen.rs:630-637, 682-685`; check `screen_filter`
- [x] **SCREEN-LIST-003**: When the list is read again, the same worktree shall stay selected, or the one in its place if it is gone.
  - Evidence: `src/screen.rs:644-653`; checks `screen_enter`, `screen_remove`
- [x] **SCREEN-LIST-004**: Where the terminal has 16 lines or more, the screen shall show the whole path of the selected worktree and the names of what is in its way.
  - Evidence: `src/screen.rs:840, 897-905`; check `screen_detail`
- [x] **SCREEN-LIST-005**: The foot of the screen shall name only keys that make sense at that moment, as many as fit, and always `?`.
  - Evidence: `src/screen.rs:926-950`; check `screen_foot`
- [x] **SCREEN-LIST-006**: The screen shall never count a program that it started itself as something in the way.
  - Evidence: `src/screen.rs:38-40, 339-355`; check `screen_own_programs`

## Doing something

- [x] **SCREEN-DO-001**: When a key would change something, the screen shall ask first and go on only when `y` is pressed.
  - Evidence: `src/screen.rs:575-620, 720-734`; checks `screen_remove`, `screen_land`, `screen_update`, `screen_new`, `screen_clean`, `screen_trash`
- [x] **SCREEN-DO-002**: When a change is asked for from the screen, the system shall run the same command as from a shell, and never with `--force`.
  - Evidence: `src/screen.rs:360-375, 582, 596, 1172`; checks `screen_event`, `screen_land`
- [x] **SCREEN-DO-003**: If a command refuses, then the screen shall name each thing in the way, and else the reason.
  - Evidence: `src/screen.rs:544-549, 1090-1126`; checks `screen_remove`, `screen_land`
- [x] **SCREEN-DO-004**: While one change runs, the screen shall start no second one and say which comes first.
  - Evidence: `src/screen.rs:713-718`; no check
- [x] **SCREEN-DO-005**: When `?` is pressed, the screen shall show every key that it takes for a command.
  - Evidence: `src/screen.rs:1063-1083`; checks `screen_keys`, `screen_keys_all`
- [x] **SCREEN-DO-006**: When text is pasted, the screen shall take it as text where one types and else ignore it.
  - Evidence: `src/screen.rs:436-440`; no check

## Drawing

- [x] **SCREEN-DRAW-001**: The screen shall keep its frame closed at any size of the terminal, with long, wide or hostile names, and not end when it is too small to draw.
  - Evidence: `src/screen.rs:822-829`; check `screen_sizes`
- [x] **SCREEN-DRAW-002**: When the selection, a panel or a count changes, the screen shall move it to its place in 200 ms, while keys already work on the new state.
  - Evidence: `src/screen.rs:164-196`, `src/look.rs:22`; check `screen_motion`
- [x] **SCREEN-DRAW-003**: While nothing changes and nothing works, the screen shall write nothing to the terminal.
  - Evidence: `src/screen.rs:424, 1290-1311`; check `screen_silence`
- [x] **SCREEN-DRAW-004**: Where `NO_COLOR` is set and not empty, the screen shall use no colour and no motion.
  - Evidence: `src/screen.rs:233, 267`; check `screen_look_plain`
- [x] **SCREEN-DRAW-005**: While there are more worktrees than lines, the screen shall scroll with the selection and mark at the right which part is shown.
  - Evidence: `src/screen.rs:844-845, 886-888, 1269`; check `screen_hundreds`

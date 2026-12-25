# Command line specs

Prefix `CLI`. Design: [command-line-design.md](command-line-design.md). A check is named by its function in `check/`.

## Arguments

- [x] **CLI-ARG-001**: The system shall accept options in any place before `--`, also before the command.
  - Evidence: `src/main.rs:137-175`; check `forms`
- [x] **CLI-ARG-002**: The system shall treat every argument after `--` as a word and not as an option.
  - Evidence: `src/main.rs:143`; checks `forms`, `go_odd`
- [x] **CLI-ARG-003**: If the command is missing or unknown, an option is unknown or not one of that command's, or the number of words is wrong, then the system shall exit with 2, print nothing on stdout without `--json`, and show the usage on stderr.
  - Evidence: `src/main.rs:176-186, 99-101`; checks `usage`, `forms`
- [x] **CLI-ARG-004**: If `--days` is given without `--purge` or without a whole number from 0, then the system shall exit with 2.
  - Evidence: `src/main.rs:153-160, 181`; check `forms`
- [x] **CLI-ARG-005**: When `--help` or `-h` stands before `--`, the system shall print the usage on stdout and exit with 0.
  - Evidence: `src/main.rs:78-80`; checks `usage`, `look_plain`

## Answers

- [x] **CLI-OUT-001**: Where `--json` is given to a command, the system shall print exactly one JSON document on stdout.
  - Evidence: `src/main.rs:85-88`; checks `usage`, `new_names`
- [x] **CLI-OUT-002**: If a command given `--json` fails, then the document shall have the field `error`.
  - Evidence: `src/main.rs:86`; check `usage`
- [x] **CLI-OUT-003**: If a command cannot do what was asked for another reason than wrong usage, then the system shall exit with 1.
  - Evidence: `src/main.rs:49-51`; checks `go`, `blockers`
- [x] **CLI-OUT-004**: When the reader of its output goes away, the system shall end without a panic.
  - Evidence: `src/main.rs:72-73`; no check

## The look

- [x] **CLI-LOOK-001**: Where a stream is no terminal, `--json` is given, or `NO_COLOR` is set and not empty, the system shall write no escape byte to that stream and leave out the frame, with the same words otherwise.
  - Evidence: `src/look.rs:83, 110, 127-135`; check `look_plain`
- [x] **CLI-LOOK-002**: The system shall use green only for finished (and for an agent's state "done"), amber only for what is in the way (and "blocked"), and red only for an error.
  - Evidence: `src/look.rs:49-66`; checks `look_meaning`, `update_text`, `look_effects`, `look_agents`
- [x] **CLI-LOOK-003**: Where `PH_PANE` is set, the system shall draw what glows in exactly `(184,44,255)` and its ground in exactly `(55,13,77)`, with no other colour within 10 of them.
  - Evidence: `src/look.rs:12-14, 289-302`; check `look_in_ph`
- [x] **CLI-LOOK-004**: Where `PH_PANE` is not set, the system shall colour what glows by its place, through purple, blue and pink in 56 cells.
  - Evidence: `src/look.rs:15-17, 315`; check `look_outside`
- [x] **CLI-LOOK-005**: When it draws a frame, the system shall close it on every line and keep it within the width of the terminal.
  - Evidence: `src/look.rs:93-163`; check `look_fits` (widths 30 to 250)
- [x] **CLI-LOOK-006**: When a name does not fit its column, the system shall cut its middle and keep both ends.
  - Evidence: `src/look.rs:364-392`; check `look_fits`
- [x] **CLI-LOOK-007**: The system shall write control characters in names as visible escapes in all text drawn for a person.
  - Evidence: `src/look.rs:427`; checks `list_text`, `look_effects`
- [x] **CLI-LOOK-008**: Where ph names the state of an agent in a worktree, the system shall show the mark of that state in its colour, and no mark for a state it does not know.
  - Evidence: `src/look.rs:55-66`; check `look_agents`

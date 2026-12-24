# ADR-003: the look on a terminal

Status: accepted on 24 December 2026. The owner asked for the look; the details are ours.

What the tool prints for a person has the look of phactory: purple neon. It has it only when standard output is a terminal, `--json` is not given, `NO_COLOR` is not set to some text and `TERM` is not `dumb`. In every other case the output is plain, byte for byte as before: no escape, no frame, no mark.

- **Neon** is exactly `(184, 44, 255)` for what glows, and `(55, 13, 77)` for a ground under it, as 24 bit colours. ph's shader finds these two and lights them. Without the shader they are the same purple on very dark purple.
- **Other colours** are phactory's: blue `(0, 176, 255)`, hot pink `(255, 94, 135)`, text `(230, 230, 230)`, dim `(150, 150, 150)`, lines `(88, 88, 92)`. Done is green `(41, 201, 121)`, an error is red `(255, 92, 92)`, running is `(79, 163, 255)` and waiting for somebody is amber `(251, 183, 41)`. Those four mean a state and nothing else.
- **What glows:** the counts at the top, ids, headings. Neon stays rare, or nothing stands out.
- **The three verdicts** are one bar, one row high: outside in neon, own in hot pink, nothing in the grey of lines, with the numbers in words beside it. A colour is never the only sign.
- **Marks** are phactory's: `●` passed, `✕` failed or a mistake, `◐` running, `○` never run or looked at, `▲` changed and waiting for somebody.
- **Motion:** the bar fills once in 200 ms, fast and then settling, `1 - (1 - t)^4`, which is phactory's own curve. While `prove` runs a test its mark turns, `◐◓◑◒`, on the last line. What the test prints goes above it, line by line, and stays. Nothing else moves. When a command is done nothing turns, the colours are reset and the cursor is shown, also when a test left them otherwise.
- **Stopping:** ctrl-c takes the turning mark away, puts the terminal back and ends the tool the way ctrl-c ends any program, so the exit is not 0. The test is stopped too, and what had passed before is kept.
- **Space:** one blank column at the left, one blank line between parts, none doubled. Text wraps at the width of the terminal and hangs under itself. A width of 0 is taken as 80. Wide characters take two cells. An id or a path that does not fit on the line starts a new one, and is broken only when it is wider than the window. Whoever wants to copy a long path uses a pipe.
- **What the data says is never a command.** On a terminal a control character in a page, a test's name, a commit or an argument is shown as text, such as `\x1b`. Only what a test under `prove` prints passes as it is, since it is the test that speaks.
- `intents print` on a terminal colours the page and changes none of its characters, but for control characters, and does not wrap.
- **The bar** stands on every command but `print`, and its parts are to scale: a verdict that has an intent has at least one cell. Standard error, with its one line of why, is never coloured. `current` has the mark `●`, as passed has.

It is one small file with no library. A library for terminals would be a dependency for a few escapes.

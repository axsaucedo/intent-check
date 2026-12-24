# ADR-003: the look on a terminal

Status: accepted on 24 December 2026. The owner asked for the look; the details are ours.

What the tool prints for a person has the look of phactory: purple neon. It has it only when standard output is a terminal, `--json` is not given, `NO_COLOR` is not set and `TERM` is not `dumb`. In every other case the output is plain, byte for byte as before: no escape, no frame, no mark.

- **Neon** is exactly `(184, 44, 255)` for what glows, and `(55, 13, 77)` for a ground under it, as 24 bit colours. ph's shader finds these two and lights them. Without the shader they are the same purple on very dark purple.
- **Other colours** are phactory's: blue `(0, 176, 255)`, hot pink `(255, 94, 135)`, text `(230, 230, 230)`, dim `(150, 150, 150)`, lines `(88, 88, 92)`. Done is green `(41, 201, 121)`, an error is red `(255, 92, 92)`, running is `(79, 163, 255)` and waiting for somebody is amber `(251, 183, 41)`. Those four mean a state and nothing else.
- **What glows:** the counts at the top, ids, headings. Neon stays rare, or nothing stands out.
- **The three verdicts** are one bar, one row high: outside in neon, own in hot pink, nothing in the grey of lines, with the numbers in words beside it. A colour is never the only sign.
- **Marks** are phactory's: `●` passed, `✕` failed or a mistake, `◐` running, `○` never run or looked at, `▲` changed and waiting for somebody.
- **Motion:** the bar fills once in 200 ms, fast and then settling, `1 - (1 - t)^3`. While `prove` runs a test its mark turns. Nothing else moves, and when a command is done nothing is left running.
- **Space:** one blank column at the left, one blank line between parts, none doubled. Text wraps at the width of the terminal and hangs under itself.
- `intents print` on a terminal colours the page and changes none of its characters.

It is one small file with no library. A library for terminals would be a dependency for a few escapes.

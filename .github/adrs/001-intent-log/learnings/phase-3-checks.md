# Learnings: the checks of phase 3

- 2026-12-24. ADR-003 gives the curve as `1 - (1 - t)^3`. phactory's own is `1 - (1 - t)^4`, in `ease` of `src/look.rs`. All colours and marks of the ADR are phactory's. No check holds the curve, since pictures are skipped on a busy machine and the ADR has to be settled first.
- 2026-12-24. The first screen check of a bar that shrinks passed a wrong stand-in, because only its neon part was counted. A mutation has to be seen to fail before a check counts for it.
- 2026-12-24. A test under `prove` can leave its own colour on and the cursor hidden. That is part of the check, since the tests print to the same terminal.
- 2026-12-24. Text that wraps at a dash cuts ids and names such as `kill-server`. Python's `textwrap` does that unless `break_on_hyphens=False`. The real page shows it, the small one does not.
- 2026-12-24. `COLUMNS` in the caller's shell overrides the size of the window in Python's `shutil.get_terminal_size`. The checks take it out before they start the tool.
- 2026-12-24. The commit of c19 says that twenty wrong stand-ins fail. It is 19. The twentieth did not reset the colour a test leaves on, and passed because the bar it draws next resets it, so the screen in the end was right.
- 2026-12-24. Both references agreed with the generator's plan and all three were wrong about the page: a row got a test after its remark was chosen, and two code spans with nothing between them are one by CommonMark 6.1. The references see the plan and never the page, so they cannot find a fault in how the page is printed.
- 2026-12-24. A generated check has to pass with other seeds before it is handed over. Seeds 1 and 3 broke c01, 3 broke c02 and 4 broke c12, all by faults of the generators. With 12 or more other seeds each, c01, c02, c12 and c13 find no difference now.

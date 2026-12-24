# Learnings at the gate of phase 2

- 2026-12-24. The check against git failed at its first run on the merged tool, on a case its own writer had called open: a row that is not in the page now. The generated history had it by accident. The fault was real.
- 2026-12-24. The commit that fixed it (`ad6a639`) says that all 16 checks pass. When it was written only c12 and c05 had been run again. All 16 were run a few minutes later and pass. Say in a commit only what was run before it.

# Learnings of phase 1, the tool

- 2026-12-24. In Markdown a table goes on until an empty line or another block, so a line of text glued below a table is a row. The tool reads it that way and reports a `bad-row`. The other reading would hide a row that lost its pipes.
- 2026-12-24. Heads without the line of dashes are not a table in Markdown. The tool reports them as a `bad-row`, or their intents would go unseen.
- 2026-12-24. The highest number an id ever had cannot be read from the lines of `git log -p`: an example in a code fence would count too. The tool reads each version of the page as a page, with two git processes in all.
- 2026-12-24. `git log` on one file leaves out a merged branch that added and dropped a row, and what a merge commit itself changed. It needs `--full-history` and `-m`. With `--follow` it also finds the page under its old name.
- 2026-12-24. An empty cell is written `|  |` by a program and `| |` by a person. Both are taken as fine, or each empty cell would be two mistakes.
- 2026-12-24. The verdicts on the real page came out as spike 4 counted by hand, at the first run: 161 intents, 2 outside, 156 own, 3 nothing.
- 2026-12-24. The tool has more lines than the 450 that were aimed for. Reading the page (Markdown blocks, line ends) and its git history take the most.

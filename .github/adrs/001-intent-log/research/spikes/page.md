# Spike 3: the page as data

**Result: the claim holds.** The page can be read into fields and printed back byte for byte. Run on 24 December 2026 with Python 3.13.6 on the frozen copy in `tests/real/`. Code: [page/page.py](page/page.py). No reference program is involved: the source of truth is the recorded page and the folder of workflow files.

```
cd .github/adrs/001-intent-log/research/spikes/page
python3 page.py roundtrip | edit | ids | odd | names
```

## Read and print

- 161 rows in 16 sections become section, what, how and proof. 31,590 bytes in, 31,590 out, 0 differ. There is no list of differing bytes because there are none.
- Rows and table heads are printed from fields. The other 95 lines (headings, prose, lists) are kept as text, so for them the match proves nothing.
- It works because the page is already in one normal form: one space round each cell, `|---|---|---|`, LF line ends. From reading the script, extra spaces or an aligned separator would not survive or not parse. The frozen page has neither.
- Changing the proof of line 250, the one row with an escaped pipe, changes that line only, and in it only the proof cell. The new text had a pipe, and it came out escaped.

## Section 2 of the research page, counted again

| | Page then | Snapshot |
|---|---|---|
| Intents | 146 | 161 |
| Sections with a table | 15 | 16 |
| Name at least one workflow | 143 | 158 |
| Say "No workflow" | 2 | 2 (lines 32, 34) |
| Real program: "Real:" | 35 | 36 |
| Owner's word: "You" in any form | 30 | 30 (26 with "You:") |
| "Fakes only" | 20 | 23, and 2 more with a small f |
| No "Real:", no "You", no tmux | 89 (61%) | 103 (64%) |
| Workflows no row names | 2 of 203 | 3 of 220 (`d29`, `m05`, `u09`) |
| Names that match no file | 0 | 0 |

The page grew after the first count, so the differences are most likely drift. My patterns may also differ from the first script's, which I did not run. The third row with no workflow is Speed (line 271): its proof is `make bench`, named in the How cell.

One workflow can prove many intents: `d12` is named by 8 rows, `d06`, `j05` and `n05` by 6 each.

## What a parser must handle

- A pipe in a cell is `\|`, also inside a code span (line 250). A backslash before anything else is text: the key `C-\` on line 62.
- Two ranges, `z01` to `z03` and `p01` to `p05` (lines 72, 73). The names between them are written nowhere.
- Names have three shapes: `d02`, `f2c`, `f7`. The name is the file name up to the first dash.
- Not every code span in a proof is a workflow: `make shader-check` (5 rows), `make test`, `caffeinate`, `full`, `~/.claude`, `src/notify.rs`, `verification.md`, `research/agent-skill-eval.md`. The last two are not in the snapshot, so a check for missing files must know what it may look for.
- A remark can limit one name: "`d12` (left only)", "`m04` (past the top only)", "`c02` (against real tmux)". Names also sit inside sentences: "a click in `p03`, with a popup open", "History: `f3a`, through the socket and not the command".
- "Real:" can say no: "Real: not yet" (lines 135, 136). It can also tell of something else than an outside program: "the daemon killed" (line 22), or of a failure: the first send to Codex did not submit (line 251).
- "You" comes as "You:", "You met it", "You saw one stale line" and "You, 24 December 2026, when you asked for it:". The last is a wish and not an acceptance. "You: "actually not good"" is a no.
- "Fakes only" can be partial: "Copilot: fakes only", "Blocked, error and every Codex state: fakes only". "Test terminal only" is a fourth label that the page's own key does not explain.
- Proof can stand outside the table. The text above Automations says all of it is fakes only. Of its 12 rows, 3 say so themselves. A reader of rows alone loses it for the other 9.
- One table has another first head: "What you or an agent can do, and why".
- No row has a Markdown link. The links are all in the text, so links in cells are untested.

## What an id column changes

- Tried on the page: 193 of 288 lines change once (161 rows, 16 heads, 16 separators). Taking the ids out gives the old bytes back, so no content is lost.
- A reader for three cells stops at the first head. Every branch of phactory that is open at that moment and touches a row gets a merge conflict.
- Today the only key of a row is its text. No two rows share it, but it changes with every rewording. Section and line number move too. An id is needed for features 6, 7 and 9.
- The page mentions "row 56 of your review page", so numbers for rows already exist elsewhere. A plain number as an id would be mistaken for those.

## What the design should take

1. Keep the page as the one file. Parse tables only, keep all other text as it is, and refuse a table that is not in normal form instead of quietly changing it.
2. Take "print it back, byte for byte" as a check on the real page. It is recorded real data.
3. Accept a table without ids for loading, and give ids once, in a change of its own.
4. Read names, ranges and the few `make` targets from the proof cell. Keep the rest of the cell as prose. Do not turn "Real:" or "You:" into a yes.
5. A range should be expanded by the tool and reported, since a new file inside it becomes proof without anybody saying so.

# Audit of worktree-tool, 2026-12-25

Commit `1b3673a`. All 163 specifications in all 8 segments were compared with the code. No code, check or specification was changed. The audit wrote this file and the overlay in `docs/arrows/`.

## Result

**150 of 163 specifications hold. 13 do not**, 3 of them (SCREEN) by reading only.

What matters most:

1. **An ignored folder named `data` is thrown away without being named** (S1). `clean` offers such a worktree as finished, and `remove` takes it without `--force`.
2. **The trash is never emptied by itself** (S2). The specification says that `remove`, `land` and `clean --yes` delete what is older than 14 days. None of them does.
3. **`go` takes only exact names** (S3). The specification says that a part of a name is enough.
4. **After the fetch, a signal does not stop `update`, `new` or `land`** (S4). In a trial `land` got SIGTERM and still merged, removed the worktree and ended with 0. The specification marks this as open already.
5. **`update` ends with 0 when a main has diverged** (S5). The design says 1.
6. **`new` copies `.env` into each new worktree, and there is a command `keep`** (O1, O2). No design or specification mentions either.
7. **Two checks can never fail** (S6, S7): `restore_refused` and `update_prunes_nothing` read values and compare nothing.

For S1, S2, S3 and S5 the checks expect what the code does, and for S2 the README does too. So these may be wanted changes whose specifications were not updated. This report follows your rule that the specifications say what is meant. If one of the changes was wanted, its specification needs the repair and not the code.

| Segment | Specs | Hold | Do not hold | Status now |
|---|---|---|---|---|
| command-line | 17 | 14 | CLI-ARG-003, CLI-LOOK-001, CLI-LOOK-007 | PARTIAL |
| list | 24 | 22 | LIST-FIND-002, LIST-GO-002 | PARTIAL |
| state | 27 | 26 | STATE-WAY-002 | PARTIAL |
| diff | 9 | 8 | DIFF-002 | PARTIAL |
| mainline | 19 | 17 | MAIN-UPD-006, MAIN-UPD-009 | PARTIAL |
| land | 16 | 16 | | AUDITED |
| trash | 29 | 28 | TRASH-PUR-001 | PARTIAL |
| screen | 22 | 19 | SCREEN-RUN-005, SCREEN-LIST-005, SCREEN-DO-005 | PARTIAL |

"Tried" below means that a throwaway repository showed it. "Read" means that it was only read in the code.

## Settled findings

The design documents settle what is right here. Nothing of this was repaired.

### Code that differs from its specification

**S1. `data` is a fifth known cache** (state, list). Tried.
- Code: `src/git.rs:14`. Check: `caches`, `check/facts.py:233-249`, expects five names and that `data/runs.csv` goes unnamed.
- Intent: STATE-WAY-002, LIST-FIND-002, `state-design.md:74`, `list-design.md:16`. All name four: `target`, `node_modules`, `.venv`, `__pycache__`.
- Effect: a merged worktree with an ignored `data/only-here.csv` had no blocker. `clean` listed it as removable and `remove` took it. It can be restored until the trash is purged. Repositories below any folder named `data` are not found at all.
- Repair: take `data` out, and correct the check. Check `walk` (`check/facts.py:61-72`) should also try a folder that is no cache.

**S2. No command purges the old trash but `trash --purge`** (trash, land). Tried.
- Code: `remove` `src/main.rs:604-631`, `clean` `src/main.rs:702-752`, `land` `src/mainline.rs:445-507`. `purge` is called only in `src/main.rs:639`.
- Intent: TRASH-PUR-001, `trash-design.md:72` and `:87`, `land-design.md:78`.
- Effect: a worktree that was 30 days in the trash was still there after `remove`, `land` and `clean --yes`. The field `purged` is missing from their JSON.
- These follow the code and need the same repair: check `purge_by_age` (`check/effects.py:736-739`), check `clean` (`check/effects.py:895`), the helper `land` (`check/mainline.py:590`), and `README.md:22`.
- Take care: with this repair, the first `remove` or `land` in a repository deletes its old trash for good.

**S3. `go` takes no part of a name** (list, screen). Tried.
- Code: `src/main.rs:439-450`. Check: `go`, `check/facts.py:1040`, expects `lo`, `SIGN` and `logi/` to fail.
- Intent: LIST-GO-002, `list-design.md:46-54`, and `wtt go PART` in `list-design.md:73`.
- Effect: `wtt go logi` finds nothing where `login` is the only match. The filter of the screen still takes a part, so the comment at `src/screen.rs:629` and the reliance in `screen-design.md:91` are wrong now.
- The usage says "the one with this name or branch" (`src/main.rs:27`) and needs the repair too.

**S4. A signal after the fetch stops nothing** (mainline, land, screen). Tried for the three commands, read for the screen.
- Code: `src/mainline.rs:63-75` only sets a flag, which is read at `:122` and `:180`.
- Intent: MAIN-UPD-009, still marked `[ ]`, and SCREEN-RUN-005.
- Effect: SIGTERM was sent while main was being moved. `update`, `new` and `land` all went on to the end with exit code 0. On the screen, Ctrl-C sends SIGTERM and waits up to 3 seconds (`src/screen.rs:273-280`), so such a change can run on after the screen has closed. Check `screen_leaves_busy` tries only a removal.

**S5. `update` ends with 0 when a main has diverged** (mainline). Tried.
- Code: `src/mainline.rs:287` counts only `blocked` and `unreachable`. Checks `update_states` (`check/mainline.py:136`) and `update_all` (`:271`) expect 0.
- Intent: `mainline-design.md:47` names `diverged` too; MAIN-UPD-006.

**S8. Control characters of an argument reach the terminal** (command-line). Tried for the first two places, read for the third.
- Code: an unknown option `src/main.rs:170`; the path of `--repo` at `src/main.rs:201` and, for `new`, at `src/mainline.rs:325`.
- Intent: CLI-LOOK-007, and CLI-LOOK-001 since it also happens in a pipe.

**S9. `?` does not name `C-c`** (screen). Read.
- Code: `src/screen.rs:1063-1077`. Its row for `esc` also leaves out "ends typing". Check `screen_keys_all` (`check/screen.py:645`) does not ask for `C-c`.
- Intent: SCREEN-DO-005 and the table in `screen-design.md:16-31`.

**S10. A question says "other keys do nothing", but any other key closes it** (screen). Read.
- Code: the text is at `src/screen.rs:398`, what happens at `:720-734`.
- Intent: `screen-design.md`, below the table of keys.

### Checks that prove nothing

**S6. `restore_refused` asserts nothing** (trash, TRASH-RES-002). `check/effects.py:449-468`: `refused()` returns what it saw and nobody looks at it. The code is right: all six cases gave exit code 1 and changed no file.

**S7. `update_prunes_nothing` asserts nothing** (mainline, MAIN-UPD-007). `check/mainline.py:328-341`: `held(r)` is read twice and never compared. The code is right: the two tags and the branch of origin were still there after `update` and `new`.

### README

**S11. `README.md:24`** says that `new` stops when origin does not answer. MAIN-NEW-005, the code and check `new_offline` go on from the last known main.

**S12. `README.md:25`** says that `land` runs the hooks `pre-merge-commit` and `commit-msg`. LAND-014, `land-design.md`, the code (`src/mainline.rs:572-579`) and check `land_hooks` name them and do not run them.

### Reliance

**S13. `land-design.md:78`**: the entry about the purge says that "the checks only see that the field is there". The field is gone. After S2 this needs a pin, which a check can give.

**S14. `list-design.md`, § Relies on**: the entry about states says "Unpinned". Check `list_text` does compare states and reasons (`check/facts.py:1007-1008`), so it can be named as the pin.

**S15. `state-design.md`, § Relies on**: the entry about wtt's own lock says "Unpinned here" and names `kill_remove` as a check that would fail. A check of this segment can reach it, so it should have a pin.

**S16. `screen-design.md:91`**: check `screen_filter` has the expected rows written into it and never runs `go`. It could not notice S3, so it does not pin the reliance on LIST-GO-002.

### Documents

**S17. Line numbers have moved.** All references into `src/main.rs` and `src/mainline.rs` were compared, and these are off. Of the references into the other five source files about half were compared, and they still fit.

| Old lines | Now | Named in |
|---|---|---|
| `main.rs` 137-430 | one line later | command-line, list |
| `main.rs` 438-456, `go` | 438-450 | list |
| `main.rs` 458-472, `shell` | 452-465 | list |
| `main.rs` 484-529, `diff` | 476-522 | diff, screen, command-line |
| `main.rs` 531-556, finding in the trash | 538-563 | trash |
| `main.rs` 579, `refused` | 586 | command-line |
| `main.rs` 618-672, `remove` and `trash` | 604-678 | trash |
| `main.rs` 686-690, the purge after a removal | gone, see S2 | trash |
| `main.rs` 705-761, `clean` | 702-760 | trash |
| `main.rs` 771-824, reasons | 762-815 | state |
| `main.rs` 826-866, `restore` | 817-857 | trash |
| `mainline.rs` 349-508 | one line later | mainline, land |
| `mainline.rs` 511-594 | one line earlier | land |

**S18. `trash-design.md:96`** (open question 2) quotes a sentence that is no longer in the README. Question 3 there and question 3 in `diff-design.md` say "not tried". Both were tried now, see O5 and O10.

## Open findings

These need your decision. Each has a recommendation.

**O1. `new` copies `.env` from the main checkout** (mainline). `src/mainline.rs:346`. No design, specification, README or check has it. Tried:
- The new worktree has the secrets of the main checkout, and nothing says so. A failed copy is not reported either.
- `.env` then counts as `ignored`, so `remove` refuses a worktree that nobody has touched. `clean` and `land` use the same list of reasons.
- Where `.env` is tracked, the edited one of the main checkout replaces the committed one, and the new worktree starts with a change.
- *Recommended:* remove it, or specify it with these three cases answered.

**O2. The command `keep` locks a worktree** (list). `src/main.rs:130, 524-536`. It is missing from the usage, README, designs, specifications and checks. Tried: it works, and the worktree then has the blocker `locked`, which `--force` cannot pass (STATE-WAY-012). wtt has no command to undo it. *Recommended:* specify it with a way back, or remove it.

**O3. Wrong usage with `--json` shows no usage** (command-line). `src/main.rs:85-102`. CLI-ARG-003 asks for the usage on stderr and makes an exception only for stdout. *Recommended:* keep the code and say so in the specification.

**O4. `diff` leaves out edits in `hidden` files** (diff). Tried: with skip-worktree or assume-unchanged, `list` names the files and `diff` shows nothing. DIFF-002 says every file on disk that differs; the design does not mention these. *Recommended:* show them, since `list` says that they would be lost.

**O5. A patch changes bytes that are not UTF-8** (diff). `src/facts.rs:621`. Tried: `git apply` takes the patch without a complaint, and the byte `E9` becomes `EF BF BD`. DIFF-007 only asks that the patch applies. *Recommended:* write the bytes as they are.

**O6. The foot has no `?` while one types or a message stands there** (screen). `src/screen.rs:915-919, 942`. Read. SCREEN-LIST-005 asks for "only keys that make sense" and "always `?`", and while one types `?` is a letter. *Recommended:* correct the specification.

**O7. Three segments use internals of others.** The owner should state these as decisions, or the others should stop using them:
- `trash` uses `run` and `tell` of `mainline` (`src/effects.rs:26, 516`), already an open question in `trash-design.md:98`;
- `list` uses `run` of `mainline` for `keep` (`src/main.rs:528`); this goes away if `keep` does;
- `screen` uses `read_repos`, `trees`, `registered` and `holds` of `list` (`src/screen.rs:326, 328, 342, 634`), partly an open question in `screen-design.md`.

*Recommended:* state `run` and `tell` in `mainline-design.md` and the reading of the list in `list-design.md`.

**O8. Three reliance cycles**: state–list, state–trash and list–trash. One edge of each stays out of the order of work and is named in `drift`. *Recommended:* leave them, or move the note (TRASH-NOTE-001, -002) to the segment that reads it first, `list`.

**O9. Files that are named but missing.**
- `AGENTS.md`: `CLAUDE.md` is a link to it, so the project has no instructions and no declared LID mode.
- `FORBIDDEN.md`: `make lint` therefore forbids nothing (`Makefile:32`).
- `holdout/run.py`: `make holdout` fails (`Makefile:28-29`).
- ADR-001 and ADR-002: the code, the checks and the designs name them as the source of the rules and of the JSON.

*Recommended:* bring them back.

**O10. `trash --purge` names an unreadable repository twice** on stderr (`src/main.rs:634, 643`). Tried. No specification covers it. *Recommended:* name it once.

**O11. The README promises more than the design**: "Nothing … goes away without being named" (`README.md:3`), while known caches and amended commits are not named (STATE-WAY-002, STATE-WAY-004). Already an open question in `state-design.md:104`. *Recommended:* name the exceptions in the README.

**O12. Files in no segment**: `check/lib.py`, `check/run.py` and `Makefile` serve all segments and are listed by none. *Recommended:* leave them so.

**O13. Check `screen_facts` reads the settings of whoever runs it.** `check/screen.py:682` starts git without the neutral environment that all other checks use, so its result can depend on `~/.gitconfig`. *Recommended:* use the helper `git`.

## Resolved in place

Only in `docs/arrows/`:

- `index.yaml`: `status`, `audited`, `audited_sha`, `next` and `drift` of all 8 segments. `blocks` and `blockedBy` were derived again from the `## Relies on` sections and came out the same.
- The 8 segment documents: status, line numbers in References, Spec Coverage, Key Findings and Work Required. All references in them were resolved afterwards.

The coverage tables now count a specification as a gap when the code differs from it. The marks `[x]` in the specification files were not touched, so 12 of the 13 gaps still have an `[x]` there.

## Checks of the audit that found nothing

- **Broken overlay**: the index is complete, its schema is current, and every segment has its document.
- **Reference coherence**: every specification ID, check name, heading and file that the documents name exists. Only line numbers moved (S17), and the files in O9 are missing.
- **Reverse orphans**: no code or check names a specification ID. This project uses `Evidence` lines instead of `@spec`.
- **Misplaced requirements**: no design document defines one.
- **Unassigned design documents**: none.

Not possible here:

- **Staleness** and **arrow structure**: the history has one commit. There is no earlier audit to compare with and nothing to replay. For the same reason this report cannot tell which code is new.
- **A project script for coherence**: none is declared, so these checks were done by hand and with a small script.

## The checks of the project

All 166 were run, in groups. **115 passed and 51 failed, all 51 because of the sandbox.** None failed for the code. The release build works.

| Refused by the sandbox | Checks |
|---|---|
| `ps` (8) | `busy`, `busy_pane`, `blockers`, `program_inside`, `purge_in_use`, `clean`, `update_hangs`, `land_blocked` |
| A terminal (39) | all 6 `look_*` in `check/look.py`, `look_effects`, `update_text`, `new_text`, `land_text`, and 29 of the 31 `screen_*` |
| `~/.gitconfig` (1) | `screen_facts`, which also needs a terminal (O13) |
| Disk images (2) | `other_disk`, `remove_other_disk` |
| git's fsmonitor daemon does not start (1) | `fsmonitor` |

Specifications without a full run, because every check that their evidence names was refused. They were read in the code. For MAIN-UPD-005 (the 30 seconds) and TRASH-PUR-003 (no answer from lsof) a part of the check passed before it was refused:

- STATE-WAY-010, STATE-WAY-012, STATE-WAY-013, STATE-BUSY-001, STATE-BUSY-002, STATE-BUSY-004
- TRASH-REM-003, TRASH-REM-004, TRASH-REM-010, TRASH-CLEAN-001 to TRASH-CLEAN-003, TRASH-PUR-003
- MAIN-UPD-005, LAND-004, LAND-016
- CLI-LOOK-002 to CLI-LOOK-006, CLI-LOOK-008
- all SCREEN specifications but SCREEN-RUN-001

Run `make test ONLY=screen`, `ONLY=look`, `ONLY=blockers`, `ONLY=busy`, `ONLY=clean`, `ONLY=purge_in_use`, `ONLY=program_inside`, `ONLY=update_hangs`, `ONLY=land_blocked`, `ONLY=disk` and `ONLY=fsmonitor` in your own terminal to close this.

These have no check, or none for a part of them. The audit tried them, and they hold: CLI-OUT-004, LIST-FIND-001 (default folder), STATE-MAIN-003 (counts), STATE-WAY-005 (`am`), DIFF-008 (no commit), TRASH-REM-008 (30 seconds), TRASH-RES-003 (the remark). SCREEN-DO-004 and SCREEN-DO-006 have no check and were only read.

## Offered, not carried out

The tool ends by offering to repair all settled findings, S1 to S18, as one change through `linked-intent-dev`. You ruled out repairs in code, checks and specifications, so this was not started. S1 comes first, since it can lose data. Before S1, S2, S3 and S5, say whether the code or the specification is what you want.

## Where the audit approved for you

- **The overlay fixes** in `docs/arrows/`: the tool applies these by itself, and I let it.
- **The new statuses**: PARTIAL for seven segments and AUDITED for `land`.
- **The three cycles**: the same edges stay left out as before, as the tool recommends.
- **The open findings O1 to O13**: the tool would have asked you. Each has my recommendation, and nothing was done about any of them.
- **The offer to repair**: the tool waits for a yes here. I did not give it, because of your instruction.

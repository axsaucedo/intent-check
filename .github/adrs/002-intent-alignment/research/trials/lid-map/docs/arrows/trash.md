# Arrow: trash

Removing worktrees, cleaning up the finished ones, getting them back, and deleting them for good.

## Status

**MAPPED** — mapped 2026-12-25, never audited (git SHA not known). Specs were written from the code and its checks.

## References

### HLD
- docs/high-level-design.md (System Design)

### LLD
- docs/intent/trash/trash-design.md

### EARS
- docs/intent/trash/trash-specs.md (29 specs)

### Tests
- check/effects.py
- check/review.py

### Code
- src/effects.rs
- src/git.rs:153-209, 472-486 (the note)
- src/main.rs:531-769, 826-866 (the commands)

## Architecture

**Purpose:** Makes a removal something that can be taken back for 14 days.

**Key Components:**
1. `Note` in `src/git.rs` — what the lock of a worktree in the trash says
2. `remove` and `put_back` in `src/effects.rs` — there and back, each safe to cut off
3. `keep` in `src/effects.rs` — holds commits that git would otherwise delete
4. `purge` and `delete` in `src/effects.rs` — the end

## Spec Coverage

| Category | Spec IDs | Implemented | Deferred | Gaps |
|----------|----------|-------------|----------|------|
| Note | TRASH-NOTE-001 to TRASH-NOTE-003 | 3 | 0 | 0 |
| Remove | TRASH-REM-001 to TRASH-REM-010 | 10 | 0 | 0 |
| Clean | TRASH-CLEAN-001 to TRASH-CLEAN-003 | 3 | 0 | 0 |
| Restore | TRASH-RES-001 to TRASH-RES-006 | 6 | 0 | 0 |
| Purge | TRASH-PUR-001 to TRASH-PUR-007 | 7 | 0 | 0 |

**Summary:** 29 of 29 active specs implemented. Checks `blockers`, `program_inside`, `purge_in_use`, `clean` and `remove_other_disk` need `ps` or disk images and were not run in the mapping. `fsmonitor` failed there, because git's daemon did not start.

## Key Findings

1. **Trash without a later removal stays for good** — the purge runs only at the end of `remove`, `land` and `clean --yes`, in the repositories that they touched, or by hand (`src/main.rs:686, 732`).
2. **It uses internals of `mainline`** — `run` and `tell` (`src/effects.rs:26, 516`).
3. **Older notes are still read** — `KEPT` and absolute paths, with no end given (`src/effects.rs:19-20`).
4. **`trash --purge` names an unreadable repository twice** — it reads them all again after the purge (`src/main.rs:629, 638`). Read from the code, not tried.

## Work Required

### Must Fix
None found.

### Should Fix
1. Run the checks that the sandbox refused, before these specs are trusted (TRASH-REM-003, TRASH-REM-004, TRASH-CLEAN-001 to TRASH-CLEAN-003, TRASH-PUR-003).

### Nice to Have
2. Say until when the trash of older versions is read.

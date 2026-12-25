# Arrow: land

Merging the work of a worktree into main and clearing the worktree away.

## Status

**MAPPED** — mapped 2026-12-25, never audited (git SHA not known). Specs were written from the code and its checks.

## References

### HLD
- docs/high-level-design.md (System Design)

### LLD
- docs/intent/land/land-design.md

### EARS
- docs/intent/land/land-specs.md (16 specs)

### Tests
- check/mainline.py (`land_*`)
- check/review.py (`reftable`)

### Code
- src/mainline.rs:444-594

## Architecture

**Purpose:** Makes the merge commit that git would make, without touching a checkout before it is certain.

**Key Components:**
1. `to_land` — whether it can land, asked before and after the fetch
2. `merge` — the merge commit, and main moved to it
3. `landed` — finds a merge that an earlier, killed run made

## Spec Coverage

| Category | Spec IDs | Implemented | Deferred | Gaps |
|----------|----------|-------------|----------|------|
| All | LAND-001 to LAND-016 | 16 | 0 | 0 |

**Summary:** 16 of 16 active specs implemented. `land_blocked` needs `ps` and `land_text` a terminal; neither was run in the mapping.

## Key Findings

1. **Two hooks do not run** — `pre-merge-commit` and `commit-msg` are only named, and only if git has `git hook list` (`src/mainline.rs:573-580`).
2. **An earlier merge is found by its message** — "Merge branch 'NAME'", so a merge with another message is not (`src/mainline.rs:538-543`).
3. **A signal after the fetch does not stop a landing** — see `mainline`, MAIN-UPD-009.

## Work Required

### Must Fix
None found here; MAIN-UPD-009 also concerns this segment.

### Should Fix
1. Decide whether the two hooks are meant to stay unrun (LAND-014).

### Nice to Have
None found.

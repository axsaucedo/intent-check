# Arrow: mainline

Keeping main up to date with origin, and starting new worktrees from it.

## Status

**MAPPED** — mapped 2026-12-25, never audited (git SHA not known). One spec is open: signals after the fetch.

## References

### HLD
- docs/high-level-design.md (System Design)

### LLD
- docs/intent/mainline/mainline-design.md

### EARS
- docs/intent/mainline/mainline-specs.md (19 specs)

### Tests
- check/mainline.py (`update_*`, `new_*`)

### Code
- src/mainline.rs:1-442

## Architecture

**Purpose:** Moves main forward and never in another way.

**Key Components:**
1. `effect` and `run` — a git that changes something, with a limit in time
2. `fetch`, `advance`, `move_main` — from origin to the local main and its checkout
3. `new`, `free`, `make` — a branch and its worktree

## Spec Coverage

| Category | Spec IDs | Implemented | Deferred | Gaps |
|----------|----------|-------------|----------|------|
| Update | MAIN-UPD-001 to MAIN-UPD-011 | 10 | 0 | 1 |
| New | MAIN-NEW-001 to MAIN-NEW-008 | 8 | 0 | 0 |

**Summary:** 18 of 19 active specs implemented; 1 gap (MAIN-UPD-009).

## Key Findings

1. **A signal after the fetch does not end wtt** — the handler stays in place and only sets a flag (`src/mainline.rs:63-75`), which is read while a fetch runs and right after it (`src/mainline.rs:122, 180`). `new`, `update` and `land` go on. Read from the code, not tried.
2. **Only `origin` counts** — a repository whose remote has another name is `no-remote` (`src/mainline.rs:166`).
3. **`effects.rs` uses `run` and `tell` from here** — internals of this segment (`src/effects.rs:26, 516`).

## Work Required

### Must Fix
1. Confirm finding 1 with a check that sends SIGTERM after the fetch, then fix it (MAIN-UPD-009).

### Should Fix
None found.

### Nice to Have
2. Decide whether `update` should end with 1 when it is only offline.

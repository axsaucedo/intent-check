# Arrow: list

Seeing every worktree of every repository, and going to one.

## Status

**MAPPED** — mapped 2026-12-25, never audited (git SHA not known). Specs were written from the code and its checks.

## References

### HLD
- docs/high-level-design.md (System Design)

### LLD
- docs/intent/list/list-design.md

### EARS
- docs/intent/list/list-specs.md (24 specs)

### Tests
- check/facts.py

### Code
- src/git.rs
- src/main.rs:190-482

## Architecture

**Purpose:** Finds the repositories, reads their worktrees without writing, and gives each one a name that all commands understand.

**Key Components:**
1. `walk` and `discover` in `src/git.rs` — which repositories there are
2. `open` in `src/git.rs` — one repository with its worktrees and its trash
3. `git` in `src/git.rs` — a git that only reads
4. `list`, `go`, `shell` and `exact` in `src/main.rs` — the commands and the naming

## Spec Coverage

| Category | Spec IDs | Implemented | Deferred | Gaps |
|----------|----------|-------------|----------|------|
| Finding | LIST-FIND-001 to LIST-FIND-006 | 6 | 0 | 0 |
| Reading | LIST-READ-001 to LIST-READ-003 | 3 | 0 | 0 |
| Showing | LIST-SHOW-001 to LIST-SHOW-009 | 9 | 0 | 0 |
| Going | LIST-GO-001 to LIST-GO-006 | 6 | 0 | 0 |

**Summary:** 24 of 24 active specs implemented.

## Key Findings

1. **Reliance cycle** — the list relies on `trash` for what to leave out (`src/git.rs:425`), and `trash` relies on the names and the search from here.
2. **The oldest git that works is written nowhere** — the shared question about branches needs a newer git, with a slower way for older ones (`src/git.rs:108`).
3. **Linux is not tried** — the README says so. The code has one branch for it (`src/effects.rs:543`).

## Work Required

### Must Fix
None found.

### Should Fix
None found.

### Nice to Have
1. Decide whether a copied repository should list the original's worktrees as missing.

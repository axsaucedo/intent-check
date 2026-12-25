# Arrow: state

Knowing whether a worktree is finished, and what would be lost or disturbed if it went away.

## Status

**MAPPED** — mapped 2026-12-25, never audited (git SHA not known). Specs were written from the code and its checks.

## References

### HLD
- docs/high-level-design.md (System Design)

### LLD
- docs/intent/state/state-design.md

### EARS
- docs/intent/state/state-specs.md (27 specs)

### Tests
- check/facts.py
- check/review.py

### Code
- src/facts.rs
- src/git.rs:39-135, 303-322 (which branch is main, trial merges)

## Architecture

**Purpose:** The one judgement that every command which removes something depends on.

**Key Components:**
1. `facts` in `src/facts.rs` — state, counts and blockers of one worktree
2. `programs` in `src/facts.rs` — who is in it, by lsof and ph
3. `merged_tree` in `src/git.rs` — trial merges that show whether main has the work

## Spec Coverage

| Category | Spec IDs | Implemented | Deferred | Gaps |
|----------|----------|-------------|----------|------|
| Main | STATE-MAIN-001 to STATE-MAIN-003 | 3 | 0 | 0 |
| Finished | STATE-FIN-001 to STATE-FIN-007 | 7 | 0 | 0 |
| In the way | STATE-WAY-001 to STATE-WAY-013 | 13 | 0 | 0 |
| Programs | STATE-BUSY-001 to STATE-BUSY-004 | 4 | 0 | 0 |

**Summary:** 27 of 27 active specs implemented. Checks `busy`, `busy_pane` and `blockers` need `ps` and were not run in the mapping.

## Key Findings

1. **Reliance cycles** — this segment relies on `list` and `trash`, and both rely on it.
2. **The README promises a little more than the code** — "nothing … without being named", while known caches and amended commits go unnamed (`src/git.rs:14`, STATE-WAY-002, STATE-WAY-004).
3. **Some merged branches never count as finished** — with an expired reflog they show as `new` or `open`, and nothing tells the user why (check `histories`).
4. **Programs of other users are not seen** — lsof is asked for this user only (`src/facts.rs:426`).

## Work Required

### Must Fix
None found.

### Should Fix
1. Decide whether the README or the code is right about what goes unnamed (STATE-WAY-002, STATE-WAY-004).

### Nice to Have
2. Tell the user when a branch cannot be proven finished (STATE-FIN-005).

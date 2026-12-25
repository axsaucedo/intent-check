# Arrow: diff

Seeing what a worktree changed since it left main, committed or not.

## Status

**MAPPED** — mapped 2026-12-25, never audited (git SHA not known). Specs were written from the code and its checks.

## References

### HLD
- docs/high-level-design.md (System Design)

### LLD
- docs/intent/diff/diff-design.md

### EARS
- docs/intent/diff/diff-specs.md (9 specs)

### Tests
- check/facts.py (`diff`, `diff_shapes`)

### Code
- src/facts.rs (`changes`)
- src/main.rs:484-529

## Architecture

**Purpose:** Compares the files on disk with the commit where the branch left main.

**Key Components:**
1. `changes` in `src/facts.rs` — base, commits, files and patch
2. `diff` in `src/main.rs` — the command and its text

## Spec Coverage

| Category | Spec IDs | Implemented | Deferred | Gaps |
|----------|----------|-------------|----------|------|
| All | DIFF-001 to DIFF-009 | 9 | 0 | 0 |

**Summary:** 9 of 9 active specs implemented.

## Key Findings

1. **A patch may be incomplete without saying so** — binary files are left out of it (check `diff`).
2. **Bytes that are not UTF-8 change in a patch** — it goes through text (`src/facts.rs:621`). Read from the code, not tried.
3. **Ignored files are left out** — although `state` names them as something that would be lost.

## Work Required

### Must Fix
None found.

### Should Fix
1. Try a patch of a file that is not UTF-8 with `git apply` (DIFF-007).

### Nice to Have
2. Say in the output that binary or ignored files are left out.

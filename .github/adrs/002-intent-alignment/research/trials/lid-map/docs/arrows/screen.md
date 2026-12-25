# Arrow: screen

Doing all of it in one place, with a key for each thing.

## Status

**MAPPED** — mapped 2026-12-25, never audited (git SHA not known). Its checks need a terminal, which the sandbox refused.

## References

### HLD
- docs/high-level-design.md (System Design)

### LLD
- docs/intent/screen/screen-design.md

### EARS
- docs/intent/screen/screen-specs.md (22 specs)

### Tests
- check/screen.py
- check/picture.py (pictures for a person to judge)

### Code
- src/screen.rs

## Architecture

**Purpose:** Shows every worktree and runs the same commands as a shell would.

**Key Components:**
1. `read` — finds out about the worktrees in threads, names first
2. `Screen::key` and `panel_key` — what each key does
3. `command` — runs wtt itself with `--json`
4. `draw` and `Canvas::changes` — the picture, and only what changed in it

## Spec Coverage

| Category | Spec IDs | Implemented | Deferred | Gaps |
|----------|----------|-------------|----------|------|
| Opening and leaving | SCREEN-RUN-001 to SCREEN-RUN-005 | 5 | 0 | 0 |
| List | SCREEN-LIST-001 to SCREEN-LIST-006 | 6 | 0 | 0 |
| Doing | SCREEN-DO-001 to SCREEN-DO-006 | 6 | 0 | 0 |
| Drawing | SCREEN-DRAW-001 to SCREEN-DRAW-005 | 5 | 0 | 0 |

**Summary:** 22 of 22 active specs implemented by reading. Only `screen_script` was run in the mapping. SCREEN-DO-004 and SCREEN-DO-006 have no check.

## Key Findings

1. **The list does not follow what happens outside** — it is read at the start, after a change, after `c`, and when a chosen worktree is gone (`src/screen.rs:403, 490-498, 801`). No key reads it again.
2. **It uses internals of `list`** — `read_repos`, `trees` and `registered` (`src/screen.rs:326, 328, 342`).
3. **A diff panics on a short commit hash** — `src/main.rs:485` cuts at ten letters. git gives longer ones, and check `screen_leaves` uses this on purpose.

## Work Required

### Must Fix
None found.

### Should Fix
1. Run `check/run.py screen` in a real terminal before these specs are trusted.

### Nice to Have
2. Decide whether a key should read the list again.
3. Add checks for SCREEN-DO-004 and SCREEN-DO-006.

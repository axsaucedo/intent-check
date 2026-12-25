# Arrow: command-line

Running wtt by hand or from a script: arguments, exit codes, JSON, and how text looks.

## Status

**MAPPED** — mapped 2026-12-25, never audited (git SHA not known). Specs were written from the code and its checks.

## References

### HLD
- docs/high-level-design.md (System Design)

### LLD
- docs/intent/command-line/command-line-design.md

### EARS
- docs/intent/command-line/command-line-specs.md (17 specs)

### Tests
- check/look.py
- check/facts.py (`usage`)

### Code
- src/main.rs:23-188, 578-595, 771-824
- src/look.rs

## Architecture

**Purpose:** One set of rules for what goes in and what comes out, for every command.

**Key Components:**
1. `parse` and `command` in `src/main.rs` — which command takes which options and words
2. `Failure` in `src/main.rs` — exit code, text and JSON fields of what did not work
3. `src/look.rs` — colours, frames, columns and widths

## Spec Coverage

| Category | Spec IDs | Implemented | Deferred | Gaps |
|----------|----------|-------------|----------|------|
| Arguments | CLI-ARG-001 to CLI-ARG-005 | 5 | 0 | 0 |
| Answers | CLI-OUT-001 to CLI-OUT-004 | 4 | 0 | 0 |
| Look | CLI-LOOK-001 to CLI-LOOK-008 | 8 | 0 | 0 |

**Summary:** 17 of 17 active specs implemented. The checks of the look need a terminal and were not run in the mapping.

## Key Findings

1. **The JSON contract has no document** — ADR-002 is named as its source (`src/effects.rs:30`, `src/mainline.rs:28`), but it is not in the repository.
2. **`restore` takes more than the usage says** — `src/main.rs:31` promises an ID only, `src/main.rs:826-832` also takes names, branches and paths.
3. **Lint checks nothing about crates** — `make lint` reads `FORBIDDEN.md`, which is not in the repository, so its list is empty (`Makefile`, target `lint`).

## Work Required

### Must Fix
None found.

### Should Fix
1. Bring back ADR-001, ADR-002 and `FORBIDDEN.md`, or take the references out.

### Nice to Have
2. Say in the usage what `restore` takes.

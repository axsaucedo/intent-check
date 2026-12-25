# High-Level Design: worktree-tool

Skeleton from mapping the code. What is marked `[inferred]` was read out of the README and the code, and nobody has confirmed it.

## Problem

*(not yet specified)*

## Approach

[inferred] `wtt` shows every git worktree of every repository in one place, creates and enters them, lands them, and clears away the finished ones. What goes away can be brought back for 14 days (`README.md`).

## Target Users

*(not yet specified)*

## Goals

*(not yet specified)*

## Non-Goals

- Nothing is ever pushed (`README.md`).

Others: *(not yet specified)*

## Tenets

*(not yet specified)*

## System Design

[inferred] One program, cut here by what a user can do. An arrow points to what a segment relies on. All of them also rely on `command-line`.

```mermaid
graph TD
  screen --> list & state & diff & mainline & land & trash
  land --> list & state & mainline & trash
  mainline --> list & state
  diff --> list & state
  trash <--> list
  trash <--> state
  list <--> state
```

| Segment | A user can | Design |
|---|---|---|
| command-line | run it by hand or from a script | [design](intent/command-line/command-line-design.md) |
| list | see every worktree and go to one | [design](intent/list/list-design.md) |
| state | know what is finished and what is in the way | [design](intent/state/state-design.md) |
| diff | see what a worktree changed | [design](intent/diff/diff-design.md) |
| mainline | keep main current and start from it | [design](intent/mainline/mainline-design.md) |
| land | merge work into main | [design](intent/land/land-design.md) |
| trash | remove, clean up, get back, delete for good | [design](intent/trash/trash-design.md) |
| screen | do all of that in one place | [design](intent/screen/screen-design.md) |

Outside of the program: `git`, `lsof`, `du`, and, where it runs in one of its panes, `ph`.

## Key Design Decisions

*(not yet specified)*. The code names ADR-001 and ADR-002 as the source of its rules, and neither is in this repository. Decisions seen in the code are in the design of each segment.

## Success Metrics

*(not yet specified)*

## References

- `README.md`
- `docs/arrows/index.yaml`

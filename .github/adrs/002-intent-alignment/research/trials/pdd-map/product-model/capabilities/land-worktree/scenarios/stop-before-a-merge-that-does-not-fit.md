---
kind: edge
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks to land one Worktree
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The branch of the Worktree conflicts with main, or main of the Repository has diverged from origin or cannot be moved
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [Branch] }
      - { entity: repository, effect: reads, facts: [Main branch] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product names the files in conflict, or why main stays
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Stop before a merge that does not fit

## Trigger

The work does not merge cleanly, or main cannot move.

## Outcome

No file, no local branch and no worktree has changed, and the developer knows
what to settle first.

## Edge cases

- A file of the developer in the main checkout that the merge would overwrite stops it too.

---
kind: edge
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer gives one name for the Worktree and its branch
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [] }
    contexts: { commands: { place: commands }, screen: { place: screen::new-worktree } }
  - text: Main of the Repository has diverged from origin or cannot be moved, or there is none
    kind: condition
    entities:
      - { entity: repository, effect: reads, facts: [Main branch, Main against origin] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product says why and makes nothing
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Main against origin] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Stop when main cannot be built on

## Trigger

Bringing main up to date ends as diverged or blocked, or there is no main with
a commit.

## Outcome

No branch and no worktree is made, and the reason is told.

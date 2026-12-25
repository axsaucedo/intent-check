---
kind: alternative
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
  - text: The branch of the Worktree is merged into main already
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [State] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product brings main of the Repository up to date with origin
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: changes, facts: [Main branch, Main against origin] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product moves the Worktree to the trash without a new merge
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: changes, from: In its place, to: In the trash, facts: [ID, Removed at] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Land what is merged already

## Trigger

The branch was merged before, here or on origin, or a landing was cut off after
its merge.

## Outcome

The worktree is in the trash, and main has no second merge of it.

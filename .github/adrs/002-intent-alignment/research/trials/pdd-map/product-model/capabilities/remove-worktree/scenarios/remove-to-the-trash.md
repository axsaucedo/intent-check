---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks to remove one Worktree
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: Nothing is in the way of removing the Worktree
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product moves the Worktree and its branch to the trash
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: changes, from: In its place, to: In the trash, facts: [ID, Removed at] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product tells how the Worktree is brought back
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name, ID] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Remove to the trash

## Trigger

The developer no longer needs a worktree.

## Outcome

The worktree is no longer listed, its branch is gone from the repository, and
both can be restored for 14 days.

## Edge cases

- A branch that another worktree has too, or that moved meanwhile, stays, and that is told.
- One that is in the trash already is not removed again; the developer is told how to restore it.

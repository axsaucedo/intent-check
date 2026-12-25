---
kind: alternative
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks to remove one Worktree
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, as: removed, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product moves the Worktree to the trash
    kind: product
    actor: developer
    entities:
      - { entity: worktree, as: removed, effect: changes, from: In its place, to: In the trash, facts: [ID, Removed at] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The trash of the same repository holds another Worktree for more than 14 days
    kind: condition
    entities:
      - { entity: worktree, as: expired, effect: reads, facts: [Removed at] }
      - { entity: repository, effect: reads, facts: [] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product deletes that other Worktree for good
    kind: product
    actor: developer
    entities:
      - { entity: worktree, as: expired, effect: removes, from: In the trash }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Delete what was kept long enough

## Trigger

A removal in a repository whose trash holds something older than 14 days.

## Outcome

The removed worktree is in the trash, and the older one is gone for good.

## Edge cases

- What cannot be deleted stays in the trash. The removal counts all the same, and the reason is told.
- The commands name what was deleted; the screen does not.

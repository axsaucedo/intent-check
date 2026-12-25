---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer chooses one Worktree from the trash to restore
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [] }
    contexts: { commands: { place: commands }, screen: { place: screen::trash } }
  - text: The Product puts the Worktree and its branch back
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: changes, from: In the trash, to: In its place, facts: [ID, Removed at] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product tells that the Worktree is back in its place
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Bring a worktree back

## Trigger

The developer needs something that was removed.

## Outcome

The worktree is listed again at its old path, on its branch and with its edits.
The screen selects it.

## Edge cases

- A worktree comes back also after its repository was moved.
- When its head was moved while it was in the trash, it stays at that commit, off the branch, and that is told.
- One whose deletion had begun is not handed back as whole.

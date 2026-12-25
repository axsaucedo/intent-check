---
kind: edge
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
  - text: Something is at the old path of the Worktree, or its branch is at another commit, checked out elsewhere or shut out by the name of another branch
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [Path, Branch] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product says what is in the way and how to clear it
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Refuse to overwrite

## Trigger

The place or the branch name was taken since the removal.

## Outcome

Nothing has changed, and the worktree can still be restored once that is
settled.

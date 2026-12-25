---
kind: validation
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
  - text: The name is no valid branch name, or a branch or another Worktree has it, or something lies at its path
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [Name, Path, Branch] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product says what is wrong with the name and makes nothing
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Refuse a name that cannot be used

## Trigger

The name is taken here, on origin or on disk, or git does not take it as a
branch name.

## Outcome

Nothing is made or left behind, and the developer knows what is in the way.

## Edge cases

- Names that differ only in case count as the same.
- A name is refused too when it and a local branch are such that one is the part before a slash of the other.
- A bare repository has no place for a new worktree and is refused.

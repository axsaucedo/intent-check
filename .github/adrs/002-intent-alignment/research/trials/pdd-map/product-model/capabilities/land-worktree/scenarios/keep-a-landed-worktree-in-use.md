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
  - text: The Product moves main of the Repository to the merge commit
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: changes, facts: [Main branch] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: Something has come in the way of removing the Worktree meanwhile
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product tells that the Worktree is not removed, and what is in the way
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name, In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Keep a landed worktree that is in use by now

## Trigger

A program enters the worktree after the merge.

## Outcome

The work is in main, the worktree is in its place, and landing it again only
removes it.

## Edge cases

- The commands also say that it has landed, and as which commit.

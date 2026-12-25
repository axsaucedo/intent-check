---
kind: edge
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks what one Worktree changed
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: Main of the Repository is not known, or the Worktree has no commit or no history in common with it
    kind: condition
    entities:
      - { entity: repository, effect: reads, facts: [Main branch] }
      - { entity: worktree, effect: reads, facts: [Head] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-changes } }
  - text: The Product says which of these it is
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-changes } }
---

# Refuse without a place to compare with

## Trigger

There is nothing to compare the worktree with.

## Outcome

No changes are shown, and the reason is given.

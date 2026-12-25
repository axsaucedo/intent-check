---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks to update main
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product fetches origin of each Repository and moves its main forward
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: changes, facts: [Main branch, Main against origin] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Developer reads how main stands in each Repository
    kind: actor
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Path, Main against origin] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Bring every main up to date

## Trigger

The developer wants to work from what others have pushed.

## Outcome

Main holds all that origin's has, and each repository is listed with what
happened.

## Edge cases

- A repository without an origin, or whose main is only ahead, is left as it is and is no failure.
- Without a local main none is made.

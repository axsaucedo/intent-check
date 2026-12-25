---
kind: validation
routes:
  commands: Commands
steps:
  - text: The Developer gives a word
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
  - text: No Worktree or more than one matches it
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [Name, Branch] }
    contexts: { commands: { place: commands } }
  - text: The Product says so and gives the path of each Worktree that matches
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Path] }
    contexts: { commands: { place: commands } }
---

# Refuse when not exactly one matches

## Trigger

The word fits nothing, or too much.

## Outcome

The shell stays where it is, and the developer sees what matched.

---
kind: validation
routes:
  commands: Commands
steps:
  - text: The Developer names what to restore
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
  - text: No Worktree or more than one in the trash goes by this word
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [ID, Name, Branch, Path] }
    contexts: { commands: { place: commands } }
  - text: The Product says so and gives the shortest ID that tells each matching Worktree apart
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [ID] }
    contexts: { commands: { place: commands } }
---

# Refuse an unclear restore

## Trigger

The word fits nothing in the trash, or more than one.

## Outcome

Nothing is restored, and the developer knows which words would do, or how to
see what is in the trash.

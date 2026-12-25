---
kind: edge
routes:
  commands: Commands
steps:
  - text: The Developer asks to purge the trash
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
  - text: A program is in a Worktree in the trash, or it is not known which programs are
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [Programs inside] }
    contexts: { commands: { place: commands } }
  - text: The Product keeps this Worktree whole and says why
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [ID, Programs inside] }
    contexts: { commands: { place: commands } }
---

# Keep what is in use

## Trigger

Something in the trash cannot be deleted safely.

## Outcome

That worktree can still be restored, all others that were old enough and free
are gone, and the command ends as failed.

## Edge cases

- A folder in the trash that is not the one wtt put there is never deleted.
- A worktree in which another worktree lies, or another disk is mounted, is kept.

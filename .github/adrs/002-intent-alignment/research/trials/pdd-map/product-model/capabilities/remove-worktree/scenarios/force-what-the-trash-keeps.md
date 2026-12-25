---
kind: alternative
routes:
  commands: Commands
steps:
  - text: The Developer asks to remove one Worktree by force
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands } }
  - text: All that is in the way of removing the Worktree is something that the trash can keep
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [In the way] }
    contexts: { commands: { place: commands } }
  - text: The Product moves the Worktree to the trash
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: changes, from: In its place, to: In the trash, facts: [ID, Removed at] }
    contexts: { commands: { place: commands } }
  - text: The Product names what is only in the trash now, and how the Worktree is brought back
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [In the way, ID] }
    contexts: { commands: { place: commands } }
---

# Force what the trash can keep

## Trigger

The developer gives up work that is nowhere else.

## Outcome

The worktree is in the trash with that work, which is named and comes back with
a restore.

## Edge cases

- A program inside, a lock, or an answer that is missing is never passed by force.

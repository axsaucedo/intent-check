---
kind: primary
routes:
  commands: Commands
steps:
  - text: The Developer asks to purge the trash, with a number of days or without
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
  - text: A Worktree is in the trash for more than that number of days, or 14
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [Removed at] }
    contexts: { commands: { place: commands } }
  - text: The Product deletes this Worktree for good
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: removes, from: In the trash }
    contexts: { commands: { place: commands } }
  - text: The Product names what is gone and what is still in the trash
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
---

# Delete for good

## Trigger

The developer wants the disk space back.

## Outcome

What was old enough is gone and cannot be restored; the rest is still in the
trash.

## Edge cases

- With 0 days all of the trash goes.
- A deletion that was cut off before is ended, whatever its age.
- A number of days that is no whole number, or that comes without a purge, is refused.

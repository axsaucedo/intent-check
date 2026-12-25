---
kind: edge
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks to update main
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: Main of one Repository has diverged from origin, or something is in its way
    kind: condition
    entities:
      - { entity: repository, effect: reads, facts: [Main branch] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product leaves main of this Repository, goes on with the others and tells the reason
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: changes, facts: [Main against origin] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Leave main where it cannot move

## Trigger

One repository cannot be updated.

## Outcome

No file and no main of that repository has changed, the others are updated, and
the command ends as failed.

## Edge cases

- Origin is given up after 30 seconds. Main then still moves forward to what the last fetch brought, and the command ends as failed.
- Nothing asks for a password, unless the ssh command that the owner has set does.
- A main that is checked out in two folders, held by a git operation, or that would overwrite a file is not moved.

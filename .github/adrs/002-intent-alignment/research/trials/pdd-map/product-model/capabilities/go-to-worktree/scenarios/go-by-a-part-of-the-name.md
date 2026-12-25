---
kind: primary
routes:
  commands: Commands
steps:
  - text: The Developer gives a name, a branch or a part of one
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
  - text: The Product finds the one Worktree that it means, exact names first
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name, Branch, Main checkout] }
    contexts: { commands: { place: commands } }
  - text: The Product hands over the path of the Worktree
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Path] }
    contexts: { commands: { place: commands } }
---

# Go by a part of the name

## Trigger

The developer knows the name, or a part of it.

## Outcome

The path of the one match is printed, or the shell stands in it.

## Edge cases

- A part is found in any case, in REPO/NAME and in the branch, and a linked worktree goes before a main checkout.
- A worktree whose folder is gone or holds something else is refused.

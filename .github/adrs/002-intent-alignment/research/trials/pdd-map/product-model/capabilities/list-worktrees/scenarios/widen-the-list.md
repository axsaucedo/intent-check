---
kind: alternative
routes:
  commands: Commands
steps:
  - text: The Developer asks for the list with main checkouts, with sizes, or for one Repository only
    kind: actor
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Path] }
    contexts: { commands: { place: commands } }
  - text: The Product measures and lists what was asked for
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Path] }
      - { entity: worktree, effect: reads, facts: [Name, Main checkout, Branch, State, In the way, Size] }
    contexts: { commands: { place: commands } }
---

# List main checkouts, sizes or one repository

## Trigger

The developer needs more than the linked worktrees, or less than every
repository.

## Outcome

As asked, the list also holds the main checkouts, or the size of each worktree
and their total, or only the worktrees of the named repository.

## Edge cases

- Any folder inside a repository names that repository.
- A folder in no repository is refused.
- A size that could not be measured is marked as not known.

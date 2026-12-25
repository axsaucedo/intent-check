---
kind: alternative
routes:
  screen: Screen
steps:
  - text: The Developer types a part of a repository's name, a name or a branch
    kind: actor
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Name] }
      - { entity: worktree, effect: reads, facts: [Name, Branch] }
    contexts: { screen: { place: screen::worktree-list } }
  - text: The Product shows only each Worktree that holds this part, in any case
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Name] }
      - { entity: worktree, effect: reads, facts: [Name, Branch] }
    contexts: { screen: { place: screen::worktree-list } }
---

# Filter the list

## Trigger

The list is longer than what the developer looks for.

## Outcome

Only what matches is shown, beside how many there are in all, until the filter
is cleared.

## Edge cases

- When nothing matches, the list says so.
- What is pasted counts as text and never as a key.

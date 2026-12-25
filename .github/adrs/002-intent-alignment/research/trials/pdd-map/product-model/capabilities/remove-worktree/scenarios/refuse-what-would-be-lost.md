---
kind: validation
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks to remove one Worktree
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: Something is in the way of removing the Worktree
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product keeps the Worktree and names each thing in the way
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Refuse what would be lost

## Trigger

The worktree holds something that exists only there, or something is at work in
it.

## Outcome

The worktree is as it was. The developer knows each thing that would be lost or
interrupted and, where there is a way past it, what to do.

## Edge cases

- A program that comes in at the last moment keeps the worktree too.
- A main checkout, and the worktree that main is checked out in, are always refused.

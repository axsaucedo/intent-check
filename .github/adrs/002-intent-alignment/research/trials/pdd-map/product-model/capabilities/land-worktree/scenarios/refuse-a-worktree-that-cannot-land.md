---
kind: validation
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks to land one Worktree
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Worktree is new, squashed, detached, on main itself or of unknown state, or something is in the way of removing it
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [State, In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product names what stops the landing
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Refuse a worktree that cannot land

## Trigger

There is nothing to land, or removing the worktree would lose or interrupt
something.

## Outcome

Main and the worktree are as before, and the developer knows why.

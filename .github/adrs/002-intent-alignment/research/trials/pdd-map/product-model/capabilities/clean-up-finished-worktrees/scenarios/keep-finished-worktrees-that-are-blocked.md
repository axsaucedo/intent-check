---
kind: edge
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks what is finished
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::finished-worktrees } }
  - text: Something is in the way of each finished Worktree, or its head moved within the last day
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [Finished, In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::finished-worktrees } }
  - text: The Product shows that each Worktree stays, and why
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name, In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::finished-worktrees } }
---

# Keep finished worktrees that something is in the way of

## Trigger

No finished worktree can go.

## Outcome

Nothing is removed, and the reason stands beside each one.

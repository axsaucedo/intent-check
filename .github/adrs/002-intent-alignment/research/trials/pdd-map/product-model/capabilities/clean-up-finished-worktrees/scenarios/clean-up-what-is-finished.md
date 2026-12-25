---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks what is finished
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::finished-worktrees } }
  - text: The Product shows each finished Worktree that can go, and each that stays with the reason
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name, State, Finished, In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::finished-worktrees } }
  - text: The Developer says yes to the clean-up
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::finished-worktrees } }
  - text: The Product moves each finished Worktree that nothing is in the way of to the trash
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: changes, from: In its place, to: In the trash, facts: [ID, Removed at] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product tells how many went to the trash
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Clean up what is finished

## Trigger

Finished worktrees have piled up.

## Outcome

Every finished worktree that nothing blocked is in the trash and can be
restored; all others are in their place.

## Edge cases

- With the commands the yes is a call of its own, which works also without asking first.
- Each one is looked at again right before it goes, and stays if something came in the way.
- What the trash of these repositories has kept for more than 14 days is deleted for good.

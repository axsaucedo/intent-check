---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks for the trash
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::trash } }
  - text: The Product gathers and measures each Worktree in the trash
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [ID, Name, Branch, Removed at, Size, Path] }
    contexts: { commands: { place: commands }, screen: { place: screen::trash } }
  - text: The Developer reads what each Worktree was and what it takes
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Branch, Removed at, Size, Path] }
    contexts: { commands: { place: commands }, screen: { place: screen::trash } }
---

# See what can be restored

## Trigger

The developer looks for something removed, or for disk space.

## Outcome

Each worktree in the trash is shown with its branch, age, size and old path,
and with the size of all together.

## Edge cases

- An empty trash is shown as empty.
- The commands show the ID that a restore takes; the screen shows the name.

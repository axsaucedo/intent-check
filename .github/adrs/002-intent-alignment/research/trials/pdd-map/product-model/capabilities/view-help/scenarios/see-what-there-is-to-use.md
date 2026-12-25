---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks for help
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::keys } }
  - text: The Product shows every command with its options, or every key
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::keys } }
---

# See what there is to use

## Trigger

The developer does not know how to do something.

## Outcome

Each command or key is shown with what it does.

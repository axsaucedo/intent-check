---
kind: validation
routes:
  commands: Commands
steps:
  - text: The Developer gives an unknown command or option, or the wrong number of names
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
  - text: The Product says what is wrong, shows the commands and does nothing else
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
---

# Correct wrong usage

## Trigger

A command is written wrongly, or missing where there is no terminal to open the
screen in.

## Outcome

Nothing has changed, and a script can tell wrong usage from a failure.

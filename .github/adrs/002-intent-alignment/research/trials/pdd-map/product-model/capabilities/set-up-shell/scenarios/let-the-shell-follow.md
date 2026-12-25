---
kind: primary
routes:
  commands: Commands
steps:
  - text: The Developer asks for what zsh needs and loads it into their shell
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
  - text: The Product gives the function for zsh
    kind: product
    actor: developer
    entities: []
    contexts: { commands: { place: commands } }
  - text: Going to a chosen Worktree from this shell now changes its folder
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [Path] }
    contexts: { commands: { place: commands } }
---

# Let the shell follow

## Trigger

The developer sets up a shell for wtt.

## Outcome

Choosing a worktree by command or on the screen moves the shell there; all
other commands work as before.

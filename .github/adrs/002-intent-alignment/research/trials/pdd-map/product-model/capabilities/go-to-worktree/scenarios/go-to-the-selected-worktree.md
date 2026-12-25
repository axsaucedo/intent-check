---
kind: primary
routes:
  screen: Screen
steps:
  - text: The Developer goes to the selected Worktree
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name, Path] }
    contexts: { screen: { place: screen::worktree-list } }
  - text: The Product closes the screen and hands over the path of the Worktree
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Path] }
    contexts: { screen: { place: screen::worktree-list } }
---

# Go to the selected worktree

## Trigger

The developer has found the worktree to work in.

## Outcome

The screen is gone, the terminal is as it was, and the shell stands in the
worktree or its path is printed.

## Edge cases

- When the folder has gone meanwhile, the screen stays, says so and reads the list again.
- A change that is running comes to its end before the screen closes; if it fails, the screen stays and says why.
- Leaving the screen without choosing prints nothing and leaves the shell where it is.

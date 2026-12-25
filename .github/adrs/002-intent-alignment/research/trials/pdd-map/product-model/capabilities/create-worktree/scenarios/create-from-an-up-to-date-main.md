---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer gives one name for the Worktree and its branch
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [] }
    contexts: { commands: { place: commands }, screen: { place: screen::new-worktree } }
  - text: The Developer settles the Repository, which is the named one, that of the selected row, or that of the current folder
    kind: actor
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Path] }
    contexts: { commands: { place: commands }, screen: { place: screen::new-worktree } }
  - text: The Product brings main of the Repository up to date with origin
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: changes, facts: [Main branch, Main against origin] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product makes the branch at main and the Worktree on it
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: creates, to: In its place, facts: [Name, Path, Branch, Head, State, Last commit, Ahead and behind] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Create from an up to date main

## Trigger

The developer wants to begin a piece of work.

## Outcome

A worktree and its branch exist at the latest main. The commands print its
path; the screen selects it in the list.

## Edge cases

- Without an origin the branch starts from the local main.
- Without a local main the branch starts from origin's main, and no local main is made.
- When a post-checkout hook fails, the whole worktree stays and the failure is told.

---
kind: primary
result: achieved
routes:
  screen: Screen
steps:
  - text: The Developer gives one name for the Worktree and its branch
    kind: actor
    actor: developer
    capability: create-worktree
    entities:
      - { entity: worktree, effect: reads, facts: [] }
    contexts: { screen: { place: screen::new-worktree } }
  - text: The Product brings main of the Repository up to date with origin
    kind: product
    actor: developer
    capability: create-worktree
    entities:
      - { entity: repository, effect: changes, facts: [Main branch, Main against origin] }
    contexts: { screen: { place: screen::worktree-list } }
  - text: The Product makes the Worktree, selects it in the list and says how to go there
    kind: product
    actor: developer
    capability: create-worktree
    entities:
      - { entity: worktree, effect: creates, to: In its place, facts: [Name, Path, Branch, Head, State, Last commit, Ahead and behind] }
    contexts: { screen: { place: screen::worktree-list } }
  - text: The Developer goes to the selected Worktree
    kind: actor
    actor: developer
    capability: go-to-worktree
    entities:
      - { entity: worktree, effect: reads, facts: [Name, Path] }
    contexts: { screen: { place: screen::worktree-list } }
  - text: The Product closes the screen and hands over the path of the Worktree
    kind: product
    actor: developer
    capability: go-to-worktree
    entities:
      - { entity: worktree, effect: reads, facts: [Path] }
    contexts: { screen: { place: screen::worktree-list } }
---

# Make it and go there

## Trigger

The developer has a new piece of work and the screen open.

## Outcome

The worktree exists, and the developer's shell stands in it or its path is
printed.

---
kind: edge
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
  - text: Origin does not answer for the Repository
    kind: condition
    entities:
      - { entity: repository, effect: reads, facts: [Main against origin] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product makes the branch at the last known main and the Worktree on it
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: creates, to: In its place, facts: [Name, Path, Branch, Head, State, Last commit, Ahead and behind] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product tells that it started from the last known main, and why
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Main against origin] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Create while origin does not answer

## Trigger

Origin cannot be reached, or gives no answer within 30 seconds.

## Outcome

The worktree is made from the last known main, and the developer knows it.

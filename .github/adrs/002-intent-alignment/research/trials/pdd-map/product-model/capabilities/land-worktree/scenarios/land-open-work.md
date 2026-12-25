---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks to land one Worktree
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Worktree has commits that main lacks, and nothing else is in the way of removing it
    kind: condition
    entities:
      - { entity: worktree, effect: reads, facts: [State, In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product asks origin for its latest main and moves main of the Repository to the merge commit
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: changes, facts: [Main branch] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product moves the Worktree to the trash
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: changes, from: In its place, to: In the trash, facts: [ID, Removed at] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product tells that the Worktree has landed and that nothing is pushed
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# Land open work

## Trigger

The work in a worktree is done.

## Outcome

Main has one new merge commit of the branch, the worktree and its branch are in
the trash, and nothing is pushed.

## Edge cases

- Without an origin the work lands on the local main.
- When origin does not answer, it goes on from the last known main and says so.
- Each pre-merge-commit and commit-msg hook that this merge did not run is named.
- The commands also say how far main is ahead of origin.

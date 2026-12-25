---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks for the list
    kind: actor
    actor: developer
    entities: []
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product looks through every Repository and reads what git and the machine know about each Worktree
    kind: product
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Path] }
      - { entity: worktree, effect: reads, facts: [Name, Path, Branch, State, Last commit, Ahead and behind, Uncommitted files, Programs inside, In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Developer reads the list
    kind: actor
    actor: developer
    entities:
      - { entity: repository, effect: reads, facts: [Path] }
      - { entity: worktree, effect: reads, facts: [Name, Branch, State, Finished, Last commit, Ahead and behind, Programs inside, In the way] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
---

# List every worktree

## Trigger

The developer wants to know which worktrees there are and how each one stands.

## Outcome

Every linked worktree stands under its repository with its branch, state, age,
distance from main and what is in the way, and the numbers of all worktrees and
of the finished ones are given.

## Edge cases

- A repository that git cannot read is named as unread, and all others are still listed.
- A worktree whose folder is gone or holds something else is listed as missing, and its uncommitted files are not known.
- Whatever cannot be found out is marked as not known and never passes for nothing.
- What lies in the trash is not listed.
- On the screen the names are there first, then what is known about each, and the sizes last.

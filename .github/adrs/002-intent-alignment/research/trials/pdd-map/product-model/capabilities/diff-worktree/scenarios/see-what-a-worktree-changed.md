---
kind: primary
routes:
  commands: Commands
  screen: Screen
steps:
  - text: The Developer asks what one Worktree changed
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Name] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-list } }
  - text: The Product compares the Worktree with the place where it left main
    kind: product
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Head] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-changes } }
  - text: The Developer reads the commits, the files and the text of the changes in the Worktree
    kind: actor
    actor: developer
    entities:
      - { entity: worktree, effect: reads, facts: [Commits since main, Changed files, Patch] }
    contexts: { commands: { place: commands }, screen: { place: screen::worktree-changes } }
---

# See what a worktree changed

## Trigger

The developer wants to know what is in a worktree without entering it.

## Outcome

The commits and each file with its added and deleted lines are shown, and the
text of the changes too, on the screen always and by the commands on request.

## Edge cases

- Untracked files count as changed files.
- A binary file has no numbers of lines.
- With a local and an origin main that diverged, the later of the two places where the branch left them counts.

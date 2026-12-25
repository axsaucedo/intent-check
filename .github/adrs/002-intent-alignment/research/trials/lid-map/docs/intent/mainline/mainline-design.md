---
parent: high-level-design
prefix: MAIN
---

# Mainline

## Context and Design Philosophy

This is the part that keeps main up to date with origin and starts new work from it: `wtt update` and `wtt new`. Landing builds on the same steps and is a segment of its own.

Main only ever fast-forwards (`src/mainline.rs:1-2`). When something is in the way, neither a file nor a ref changes. The code is `src/mainline.rs:23-442`.

## Changing git calls

Reading and changing use different preparations of git. `effect` keeps the owner's settings, filters and variables, since files written without them would be wrong. It drops only what would point git at another repository, and nothing may ask for a password (`src/mainline.rs:77-100`). When the owner set no ssh command, ssh gets `BatchMode=yes`.

## Fetching

`fetch` asks origin for its branches (`src/mainline.rs:164-182`):

- It is given up after 30 seconds. It runs in a session of its own, which is stopped as a whole: first SIGTERM, then SIGKILL after 2 seconds (`src/mainline.rs:143-153`).
- It never prunes, whatever the settings say. Pruning also deletes local tags, and a tag can be all that holds a commit (`src/mainline.rs:25-26`).
- A mirror configuration, or none, is refused as `blocked`: such a fetch would write into local branches (`src/mainline.rs:169-176`).
- Ctrl-C, SIGTERM and SIGHUP while it runs stop it, and the command does not go on with the last known state (`src/mainline.rs:179-181`).

## Moving main

| Result | Meaning | Stops `new` and `land` |
|---|---|---|
| `updated` | main moved forward, by so many commits | no |
| `current` | nothing to do, or there is no local main | no |
| `ahead` | main has commits that origin lacks, or origin has no such branch | no |
| `no-remote` | there is no origin | no |
| `unreachable` | the fetch failed; main still moves to what an earlier fetch brought | no |
| `diverged` | both sides have commits of their own | yes |
| `blocked` | something is in the way, and `detail` says what | yes |

`move_main` compares first. Then it acts by where main is checked out (`src/mainline.rs:223-268`):

- **Nowhere:** a local fetch into the branch, because `update-ref` would not notice a rebase that holds main.
- **In one folder:** `git merge --ff-only` there, without autostash and without overwriting ignored files. Whether the branch can be locked is asked before, because git writes files first and moves the branch after that.
- **In two folders:** refused, since only one of them would move.

A folder with an operation under way, or one that is missing, blocks it.

`wtt update` does this for every repository, or for the one of `--repo`, and one that fails does not stop the others. The exit code is 1 when any is `diverged`, `blocked` or `unreachable` (`src/mainline.rs:283-304`).

## New worktrees

`wtt new NAME` makes the branch NAME and its worktree at `.github/worktrees/NAME` in the main checkout (`src/mainline.rs:320-360`):

1. The name must be one that git takes as a branch name and gives back unchanged.
2. The name and the place must be free: no branch here or on origin that is equal but for case, no branch that needs the name as a folder, nothing on disk, no worktree that git still knows there. This is asked before and after the fetch.
3. Main is brought up to date. `diverged` and `blocked` stop it.
4. The branch is made, then the worktree. It starts from the local main, or from origin's when there is no local one, and follows neither.
5. If nothing ignores the folder of worktrees yet, a line goes into `.git/info/exclude`.

If making the worktree fails, the branch and the empty folders are taken away again. A failing post-checkout hook leaves a whole worktree, as plain git does, and is reported (`src/mainline.rs:408-427`).

A repository without a main checkout has no place for a new worktree and is refused.

## Decisions & Alternatives

| Decision | Chosen | Alternatives Considered | Rationale |
|----------|--------|------------------------|-----------|
| Output of git | Into a file | A pipe | A program that git leaves behind, such as a shared ssh connection, would keep a pipe open (`src/mainline.rs:102-103`) |
| Moving main when it is checked out nowhere | `git fetch .` | `git update-ref` | git then refuses when a rebase in some worktree holds main (`src/mainline.rs:247`) |
| Pruning | Always off | The owner's setting | A tag can be all that holds a commit (`src/mainline.rs:25`) |
| Branch before worktree | Two git calls | `git worktree add -b` | After a failure the branch is known to be ours to take away (`src/mainline.rs:407`) |
| Housekeeping of git | Off in these calls | The owner's setting | It would count towards the limit of a fetch, and start in every repository at once (`src/mainline.rs:88`) |
| Place of new worktrees | `.github/worktrees` | Beside the repository, a setting | [inferred] A convention of the author; the checks call it "where the owner's rules put it" (`check/lib.py:137`) |
| Unreachable origin | `new` goes on and says so | Stop | [inferred] Work can start offline |

## Open Questions & Future Decisions

### Deferred
1. After the fetch has ended, Ctrl-C and SIGTERM only set a flag that nothing reads any more, because the handler stays in place (`src/mainline.rs:63-75, 122`). wtt itself goes on with `new`, `update` or `land`. Ctrl-C in a terminal still reaches a git that it runs just then, and that may make the command fail; SIGTERM to wtt alone does not. See MAIN-UPD-009. Read from the code, not tried.
2. Only `origin` is known as a remote. Repositories that use another name count as `no-remote`.
3. The 30 seconds and the folder `.github/worktrees` cannot be set.
4. `update` calls it an error when origin cannot be reached, while `new` and `land` go on. Is that difference meant?

## Relies on

- [inferred] Which branch is main, and which of its two tips counts, is decided there (`state` § Which branch is main, STATE-MAIN-001). Pinned by `update_odd` in `check/mainline.py`.
- [inferred] A folder with an operation under way is not moved, by the same list of operations (`state` § What is in the way, STATE-WAY-005). Pinned by `update_held` in `check/mainline.py`.
- [inferred] A new branch keeps the reflog entry of its start, by which it is told from a merged one (`state` § What finished means, STATE-FIN-002). Pinned by `new_event` in `check/mainline.py`.
- [inferred] Repositories to update are those that the search finds, main checkouts included (`list` § Finding repositories, LIST-FIND-001, LIST-FIND-004). Pinned by `update_all` in `check/mainline.py`.
- [inferred] Results are drawn with amber for what blocks and red for what cannot be reached (`command-line` § The look, CLI-LOOK-002). Pinned by `update_text` in `check/mainline.py`.

## References

- `src/mainline.rs:1-442`
- Checks: `update_*` and `new_*` in `check/mainline.py`
- External: `git`, `ssh`

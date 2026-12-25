---
parent: high-level-design
prefix: STATE
---

# State

## Context and Design Philosophy

This is the part that tells a person whether a worktree is finished, and what would be lost or disturbed if it went away. The list shows its answers, and `remove`, `clean` and `land` act on them.

Two ideas run through it:

- **One judge.** Whatever removes a worktree asks the same function as the list, so the two cannot disagree (`src/facts.rs:72-74`).
- **No answer is not a good answer.** A question that could not be answered becomes a reason of its own and stops a removal (check `unknown`).

The code is `src/facts.rs`, apart from `changes`, with the question of what main is in `src/git.rs:79-135`.

## Which branch is main

Main is the branch that `origin/HEAD` names if that branch exists, else `main`, else `master`, else unknown (`src/git.rs:95-96`).

There can be a local main and one of origin. If one contains the other, the later one is asked. If they have diverged, both are asked, and numbers are those against the local one (`tips`, `src/git.rs:97-102`; `src/facts.rs:76-77`).

## What finished means

Finished is `merged` or `squashed` (`src/facts.rs:66-70`).

| State | When |
|---|---|
| `main` | on the main branch itself |
| `new` | main has everything and the branch's reflog shows no commit of its own, or there is no commit yet |
| `merged` | main has all its commits, and its reflog shows one of its own |
| `squashed` | main does not have the commits, but merging the branch would add nothing |
| `open` | main lacks work of it, or a rebase or bisect runs, or it cannot be proven otherwise |
| `detached` | on no branch |
| `unknown` | it is not known which branch is main |

`squashed` needs three answers (`state_against`, `src/facts.rs:350-372`):

1. Merging the branch into main gives main's own tree.
2. So does merging with the branch's start as the base. This sees what main took back after a merge.
3. The branch's tree differs from that at its start.

The trial merges write only to a temporary folder. The merge drivers from the settings are made to fail there, since one that keeps main's side would hide missing work (`src/git.rs:303-321`).

With a diverged main, both must hold the work (`src/facts.rs:325-331`).

## What is in the way

A blocker is a kind with names (`src/facts.rs:48-51`). `--force` may pass those that the trash keeps (`forceable`, `src/facts.rs:209`).

| Kind | What it names | `--force` |
|---|---|---|
| `changed` | tracked files that differ, conflicts, moved submodules | yes |
| `untracked` | each file; a repository inside as a folder | yes |
| `ignored` | ignored files and folders, without the known caches | yes |
| `hidden` | files on disk marked skip-worktree or assume-unchanged | yes |
| `submodule` | submodules that are set up, or taken down with their git folder still there | yes |
| `commits` | commits that only this worktree or its branch has | yes |
| `operation` | a rebase, am, merge, merge autostash, cherry-pick, revert or bisect under way | yes |
| `busy` | programs with their folder or an open file in it | no |
| `locked` | the reason of somebody's `git worktree lock` | no |
| `nested` | other worktrees inside it, and repositories inside that have worktrees elsewhere | no |
| `main` | the main checkout or the main branch | no |
| `other-disk` | it lies on another disk than the git folder | no |
| `missing` | its folder is gone or holds something else | no |
| `unknown` | each question without an answer | no |

`clean` adds one more kind, `recent`, which belongs to `trash`.

Details that are easy to miss:

- **Known caches** are ignored folders named `target`, `node_modules`, `.venv` or `__pycache__`, and a `.venv` that ignores itself. They are never named. A link or a file of that name is (`is_cache`, `src/facts.rs:415-424`).
- **Status** overrides every setting that can hide a file (`src/facts.rs:384-388`).
- **Commits** count as held by another local branch, a tag, or origin's main. A branch on origin other than main does not count (check `commit_blockers`). Amended or rebased commits are not named, since they have a successor; one left behind on a detached HEAD is (`left_behind`, `src/facts.rs:261-272`).
- **Our own lock** is not `locked`: it is that of a removal or restore that was cut off (`src/facts.rs:144-145`).

## Who is in it

`lsof` is asked once for all programs. The answer counts only if lsof succeeded and shows wtt itself (`programs`, `src/facts.rs:449-489`). Not counted are wtt, its children, and git's own fsmonitor daemon.

Where `PH_SOCK` is set, `ph ls --json` tells which pane stands in the program's folder and what its agent does. With two panes in one folder there is no telling which, so none is shown (`src/facts.rs:491-520`).

## Saying what is in the way

For each kind there are words for what to do about it (`next_step`, `src/main.rs:802-814`), for example "stop it or leave the folder, then run this again". At most 10 names stand in the text, and the JSON has all. `--force` is only suggested when it would pass everything that is there (`reasons`, `src/main.rs:772-788`).

## Decisions & Alternatives

| Decision | Chosen | Alternatives Considered | Rationale |
|----------|--------|------------------------|-----------|
| One function for list and removal | `facts()` | A check of its own in the removal | The list and the removal cannot disagree (`src/facts.rs:73`) |
| Telling `new` from `merged` | The branch's reflog | Commit counts | [inferred] Both have no commits ahead. A missing reflog proves nothing, so such a branch is never called finished |
| Recognising a squash | Trial merges, twice | Comparing patches | The second one sees what main took back (`src/facts.rs:366`); a "spike 2" with the histories is mentioned but not in the repository |
| Merge drivers in a trial | Made to fail | The owner's settings | One can answer "keep main" and hide missing work (`src/git.rs:310`) |
| Programs of a worktree | One lsof for everything | One for each folder | As fast as asking for one folder (`src/facts.rs:449`) |
| Known caches | Not named | Named as ignored | Tools can fill them again (`src/git.rs:13`) |
| `busy` with `--force` | Still stops | Passes | [inferred] The trash cannot protect a program whose folder moves away |

## Open Questions & Future Decisions

### Deferred
1. The README promises that nothing which exists only in a worktree goes away without being named. Known caches and amended commits are not named. Is that exception meant to be told to users?
2. A branch that was merged but whose reflog has expired shows as `new`, and one squashed as `open`. The checks expect it (`histories`). Such worktrees never count as finished, and nothing tells the user why.
3. The kinds of blockers and the states are said to be defined in ADR-001 and ADR-002, which are not in this repository.
4. lsof sees only the programs of this user (`src/facts.rs:426`). A program of another user in the worktree would not be named.
5. Kinds are plain strings, matched by text in `main.rs`, `mainline.rs` and `screen.rs`. A new kind has to be added by hand in `forceable` and `next_step`.

## Relies on

- [inferred] Worktrees inside another are looked for among those that the search for repositories has found, so one outside of the roots may not be named (`list` § Finding repositories, LIST-FIND-001). Pinned for one that is found by `fixed_blockers` in `check/facts.py`.
- [inferred] Everything is asked without changing the repository (`list` § Reading writes nothing, LIST-READ-001). Pinned by `writes_nothing` in `check/facts.py`.
- [inferred] A lock that carries wtt's own note is not reported as `locked` (`trash` § The note, TRASH-NOTE-002). Unpinned here; `kill_remove` in `check/effects.py` would fail without it.
- [inferred] Reasons are drawn in amber with the shared frame (`command-line` § The look, CLI-LOOK-002). Pinned by `look_meaning` in `check/look.py`.

## References

- `src/facts.rs:14-540`, `src/git.rs:79-135, 303-321`, `src/main.rs:771-824`
- Checks: `check/facts.py`, `check/review.py`
- External: `git`, `lsof`, `ph`

# State specs

Prefix `STATE`. Design: [state-design.md](state-design.md). A check is named by its function in `check/`.

## Main

- [x] **STATE-MAIN-001**: The system shall take as main the branch that `origin/HEAD` names if it exists, else `main`, else `master`, and else say that main is unknown.
  - Evidence: `src/git.rs:95-96`; check `which_main`
- [x] **STATE-MAIN-002**: When one of the local main and origin's main contains the other, the system shall compare with the one that is ahead.
  - Evidence: `src/git.rs:97-102`; check `main_ahead`
- [x] **STATE-MAIN-003**: While the local main and origin's main have diverged, the system shall call a branch finished only when both hold its work, and count ahead and behind against the local one.
  - Evidence: `src/facts.rs:76-77, 325-331`; check `diverged` (the counts are in no check)

## Finished

- [x] **STATE-FIN-001**: The system shall call a worktree finished when its state is `merged` or `squashed`, and in no other state.
  - Evidence: `src/facts.rs:66-70`; check `histories`
- [x] **STATE-FIN-002**: When main contains every commit of a branch whose reflog shows a commit of its own, the state shall be `merged`; without such an entry it shall be `new`.
  - Evidence: `src/facts.rs:352-357`; check `histories`
- [x] **STATE-FIN-003**: When main lacks commits of a branch but merging it, both from git's base and from the branch's start, would leave main's files as they are, and the branch did change files, the state shall be `squashed`.
  - Evidence: `src/facts.rs:362-371`; check `histories`
- [x] **STATE-FIN-004**: If main took a squash back, changed the same lines again, or has only a part of the work, then the state shall be `open`.
  - Evidence: `src/facts.rs:363-371`; check `histories`
- [x] **STATE-FIN-005**: If it cannot be proven that main has the work (no reflog, objects missing, or a merge driver that keeps main's side), then the system shall not call the worktree finished.
  - Evidence: `src/facts.rs:353, 363`, `src/git.rs:310-318`; checks `histories`, `partial_clone`
- [x] **STATE-FIN-006**: While a rebase or bisect runs in a worktree, its state shall be `open`.
  - Evidence: `src/facts.rs:314-316`; check `other_states`
- [x] **STATE-FIN-007**: The state shall be `main` on the main branch, `detached` on no branch, and `unknown` when main is not known.
  - Evidence: `src/facts.rs:312-321`; check `other_states`

## In the way

- [x] **STATE-WAY-001**: The system shall name as `changed`, `untracked`, `ignored`, `hidden` and `submodule` every file and submodule of a worktree that would be lost, whatever git's settings hide.
  - Evidence: `src/facts.rs:157-187, 232-247, 384-413`; checks `counts`, `file_blockers`
- [x] **STATE-WAY-002**: The system shall not name ignored folders called `target`, `node_modules`, `.venv` or `__pycache__`, and shall name links and files of those names.
  - Evidence: `src/facts.rs:415-424`; check `caches`
- [x] **STATE-WAY-003**: The system shall name as `commits` those of HEAD, of the branch and of the worktree's private refs that no other local branch, no tag and not origin's main holds.
  - Evidence: `src/facts.rs:285-310`; check `commit_blockers`
- [x] **STATE-WAY-004**: The system shall name commits that were left behind on a detached HEAD, and not those that an amend or rebase replaced.
  - Evidence: `src/facts.rs:261-283`; checks `left_behind`, `left_behind_or_rewritten`
- [x] **STATE-WAY-005**: While a rebase, am, merge, cherry-pick, revert or bisect is under way, the system shall name it as `operation`, and edits that a merge put aside as `merge autostash`.
  - Evidence: `src/facts.rs:214-229`; checks `operation_blockers`, `merge_in_trash` (no check for am here)
- [x] **STATE-WAY-006**: The system shall name as `submodule` one that was taken down while its git folder is still in the worktree's git folder.
  - Evidence: `src/facts.rs:169-182, 256`; check `deinit_submodule`
- [x] **STATE-WAY-007**: The system shall name as `nested` every known worktree inside another, and every repository inside that has a worktree outside of it.
  - Evidence: `src/facts.rs:146-180, 250`; checks `fixed_blockers`, `repository_inside_named`
- [x] **STATE-WAY-008**: The system shall name as `locked`, with its reason, a worktree that somebody locked, and as `main` the main checkout and any worktree on the main branch.
  - Evidence: `src/facts.rs:139-145`; check `fixed_blockers`
- [x] **STATE-WAY-009**: If the folder of a worktree is gone, plain, a clone or a copy of another, then the system shall name it as `missing`.
  - Evidence: `src/git.rs:383-389`, `src/facts.rs:188-190`; check `missing`
- [x] **STATE-WAY-010**: If a worktree lies on another disk than its git folder, then the system shall name that as `other-disk`.
  - Evidence: `src/facts.rs:150-155`; check `other_disk` (needs a disk image, not run here)
- [x] **STATE-WAY-011**: If a question about a worktree gets no answer, then the system shall name it as `unknown`, with what git said about it where git gave a reason.
  - Evidence: `src/facts.rs:162-200`; checks `unknown`, `busy_unknown`, `status_fails`
- [x] **STATE-WAY-012**: `--force` shall be able to pass `changed`, `submodule`, `untracked`, `ignored`, `hidden`, `commits` and `operation`, and no other kind.
  - Evidence: `src/facts.rs:209-211`; check `blockers` (needs `ps`, not run here)
- [x] **STATE-WAY-013**: When it refuses, the system shall say for each kind what is in the way and, where there is a next step, what to do, and suggest `--force` only when that would pass everything named.
  - Evidence: `src/main.rs:771-824`; check `blockers` (needs `ps`, not run here)

## Who is in it

- [x] **STATE-BUSY-001**: The system shall name as `busy`, with name and pid, every program of this user that has its folder or an open file in the worktree, the caller's shell too.
  - Evidence: `src/facts.rs:451-513`; check `busy` (needs `ps`, not run here)
- [x] **STATE-BUSY-002**: The system shall not count itself, the programs it started, or git's fsmonitor daemon as `busy`.
  - Evidence: `src/facts.rs:477-487`; checks `busy`, `fsmonitor` (neither can pass in the sandbox)
- [x] **STATE-BUSY-003**: If lsof fails, is not there, or does not show wtt itself, then the system shall say that it is unknown which programs are in the worktree.
  - Evidence: `src/facts.rs:457, 485`; check `busy_unknown`
- [x] **STATE-BUSY-004**: Where `PH_SOCK` is set, the system shall ask ph for its panes and give the pane of a program if exactly one stands in the program's folder. Where it is not set, ph shall not be asked.
  - Evidence: `src/facts.rs:492-520`; check `busy_pane` (needs `ps`, not run here)

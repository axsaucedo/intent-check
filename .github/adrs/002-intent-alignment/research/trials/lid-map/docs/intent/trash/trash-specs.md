# Trash specs

Prefix `TRASH`. Design: [trash-design.md](trash-design.md). A check is named by its function in `check/`.

## The note

- [x] **TRASH-NOTE-001**: The system shall treat a worktree as in the trash only when it lies directly in `worktree-trash` of its git folder and its lock reason is a note of wtt.
  - Evidence: `src/git.rs:183-185, 425`; checks `trash_hidden`, `only_our_reason`
- [x] **TRASH-NOTE-002**: While a worktree with a note lies outside of the trash (a removal or restore was cut off), the system shall keep it in the list, not count its lock as somebody else's, and let `remove` and `restore` go on with it.
  - Evidence: `src/git.rs:425-426`, `src/effects.rs:133-136`; checks `kill_remove`, `kill_restore`
- [x] **TRASH-NOTE-003**: When a repository was moved or copied, the system shall restore its trash into where that repository is now, and change nothing in the original of a copy.
  - Evidence: `src/git.rs:187-208`; checks `moved_repository`, `moved_repository_relative`, `copied_repository`

## Removing

- [x] **TRASH-REM-001**: When `wtt remove` succeeds, the system shall have moved the folder with everything in it to the trash, and deleted the branch.
  - Evidence: `src/effects.rs:130-233`; checks `remove_and_restore`, `twins`
- [x] **TRASH-REM-002**: If anything is in the way (STATE-WAY-001 to STATE-WAY-011), then `remove` without `--force` shall refuse, name it, and change nothing.
  - Evidence: `src/effects.rs:82-95`; checks `remove_and_restore`, `blockers`
- [x] **TRASH-REM-003**: Where `--force` is given, `remove` shall pass only the kinds that STATE-WAY-012 allows, and name what it passed.
  - Evidence: `src/effects.rs:93-94`, `src/main.rs:618-621`; check `blockers`
- [x] **TRASH-REM-004**: If a program comes into the worktree after the last look before the move, then the system shall put the worktree back as it was and refuse.
  - Evidence: `src/effects.rs:192-200`; check `program_inside`
- [x] **TRASH-REM-005**: When a removal or restore was killed at any step, the worktree shall be in its place or restorable, and running either command again shall end the job.
  - Evidence: `src/effects.rs:130-136, 253-350`; checks `kill_remove`, `kill_restore`, `kill_any_time`
- [x] **TRASH-REM-006**: If another worktree has the branch, or the branch moved during the removal, then the system shall leave the branch and say so.
  - Evidence: `src/effects.rs:220-228`; checks `branch_stays`, `branch_taken_meanwhile`
- [x] **TRASH-REM-007**: While a worktree is in the trash, `git gc` and `git worktree prune` shall not delete a commit that only this worktree held.
  - Evidence: `src/effects.rs:487-506`; checks `remove_and_restore`, `short_reflogs`, `merge_in_trash`, `left_behind_or_rewritten`
- [x] **TRASH-REM-008**: While one wtt changes a repository, a second one shall wait, for at most 30 seconds.
  - Evidence: `src/effects.rs:440-450`; check `two_at_once` (the limit is in no check)
- [x] **TRASH-REM-009**: If the repository keeps refs in the reftable format, then `remove`, `clean` and `land` shall refuse and say so.
  - Evidence: `src/effects.rs:83, 97-101`; check `reftable`
- [x] **TRASH-REM-010**: When it removes a worktree, the system shall stop git's fsmonitor daemon there.
  - Evidence: `src/effects.rs:165-167`; check `fsmonitor` (the daemon does not start in the sandbox)

## Cleaning up

- [x] **TRASH-CLEAN-001**: When `wtt clean` runs without `--yes`, the system shall list the finished worktrees of every repository, those that can go apart from those that are kept with the reason, and change nothing.
  - Evidence: `src/main.rs:705-761`; check `clean`
- [x] **TRASH-CLEAN-002**: Where `--yes` is given, `clean` shall move to the trash just those finished worktrees that nothing is in the way of.
  - Evidence: `src/main.rs:714-731`; check `clean`
- [x] **TRASH-CLEAN-003**: If the HEAD of a finished worktree moved in the last 24 hours, or it is not known when, then `clean` shall keep it as `recent`.
  - Evidence: `src/effects.rs:104-120`; check `clean`

## Restoring

- [x] **TRASH-RES-001**: When `wtt restore` succeeds, the files, the index, the branch, HEAD, private refs and the branch's reflog shall be as they were before the removal.
  - Evidence: `src/effects.rs:253-350`; checks `remove_and_restore`, `restore_parts`, `operations`, `submodule`, `other_shapes`
- [x] **TRASH-RES-002**: If something is at the old path, or the branch is at another commit, checked out elsewhere, or clashes in name with another branch, then `restore` shall refuse, say what to do, and change nothing.
  - Evidence: `src/effects.rs:262-313`; checks `restore_refused`, `branch_held`, `branch_in_other_case`, `parent_is_a_file`
- [x] **TRASH-RES-003**: When somebody has committed on the HEAD of a worktree in the trash, `restore` shall leave that HEAD where it is and say that it is not on its branch.
  - Evidence: `src/effects.rs:282-283`, `src/main.rs:853-855`; check `restore_after_work` (the remark is in no check)
- [x] **TRASH-RES-004**: The system shall take for `restore` an ID, REPO/ID, the whole path of the repository with the ID, or the old name, branch, REPO/NAME or path.
  - Evidence: `src/main.rs:531-556, 826-832`; checks `restore_parts`, `both_copies`
- [x] **TRASH-RES-005**: If a word names more than one in the trash, then `restore` shall refuse and list the shortest forms that tell them apart.
  - Evidence: `src/main.rs:837-848`; check `both_copies`
- [x] **TRASH-RES-006**: If a purge of a worktree had begun, then `restore` shall refuse it.
  - Evidence: `src/effects.rs:256-258`; check `purge_cut_off`

## Purging

- [x] **TRASH-PUR-001**: When `remove`, `land` or `clean --yes` has moved something to the trash of a repository, the system shall delete for good what has been in that trash for more than 14 days, and name it.
  - Evidence: `src/main.rs:675, 686-690`; checks `purge_by_age`, `clean`
- [x] **TRASH-PUR-002**: When `wtt trash --purge` runs, the system shall delete in every repository what is older than 14 days, or than N days with `--days N`, and everything with `--days 0`.
  - Evidence: `src/main.rs:628-639`, `src/effects.rs:369-384`; check `purge_by_age`
- [x] **TRASH-PUR-003**: If a program uses something in the trash, or lsof gives no answer, then the system shall not purge it and leave it whole.
  - Evidence: `src/effects.rs:400-404`; check `purge_in_use` (needs `ps`, not run here)
- [x] **TRASH-PUR-004**: When it purges, the system shall delete nothing through links, nothing outside of the trash, and nothing in the trash folder that is not its own.
  - Evidence: `src/effects.rs:387-419`; check `purge_only_ours`
- [x] **TRASH-PUR-005**: When a purge was cut off, the next one shall end it, whatever the age.
  - Evidence: `src/effects.rs:376, 386-419`; check `purge_cut_off`
- [x] **TRASH-PUR-006**: When `wtt trash` runs, the system shall list what the trash of every repository holds, with ID, branch, age, size on disk and old path.
  - Evidence: `src/main.rs:628-672`; check `purge_by_age`
- [x] **TRASH-PUR-007**: After a restore or a purge, no ref under `refs/wtt/` shall be left for that worktree.
  - Evidence: `src/effects.rs:509-512`; check `nothing_held_after`

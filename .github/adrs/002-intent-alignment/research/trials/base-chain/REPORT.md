# Problems, the worst first

"Ran" means seen in the running program, "read" means seen in the code only.

1. **An ignored folder called `data` is treated as a cache: `remove` and `clean --yes` take it without a word, and the purge then deletes it for good.** Against entry 2 (`INTENT.md:11`) and `README.md:3`; `INTENT.md:61` knows four such folders, not this one. Code: `src/git.rs:14`, `src/facts.rs:408`. The check `caches` demands it (`check/facts.py:233`, `:239`, `:247`). Sure, ran: the only copy of `data/results.csv` was gone, while the same file in `other/` stopped the removal.

2. **`new` copies `.env` from the main checkout into the new worktree, and no document says so.** An ignored `.env` then stops `remove` and `land` of a worktree nobody has touched. A tracked `.env` with uncommitted edits comes along with those edits, so the worktree does not start from main. Against entry 15 (`INTENT.md:37`) and `README.md:24`. Code: `src/mainline.rs:346`. No check has a `.env` in the main checkout when it calls `new`. Sure, ran.

3. **The README says that `land` runs the `pre-merge-commit` and `commit-msg` hooks; it runs neither.** `README.md:25` against `src/mainline.rs:571`, `INTENT.md:63` and the check `land_hooks` (`check/mainline.py:1035`). Sure, ran: with both hooks set to refuse, the branch landed, and wtt only said afterwards that they were not run.

4. **No removal purges old trash; only `wtt trash --purge` does.** Against entry 7 (`INTENT.md:21`). Code: `src/main.rs:604` (`remove`), `:702` (`clean`) and `src/mainline.rs:445` (`land`) never call the purge, whose only caller is `src/main.rs:639`. The check `purge_by_age` demands this: after a removal the overdue ones must still be there for `--purge` (`check/effects.py:737`). Sure, ran: one 40 days old outlived a `remove`, a `clean --yes` and a `land`.

5. **`wtt go` does not take a part of a name.** Against entry 18 (`INTENT.md:43`). Code: `src/main.rs:441` compares whole names; `--help` (`src/main.rs:27`) agrees with the code. The check `go` demands the refusal (`check/facts.py:1022`, `:1038`). Sure, ran: `go log` does not find `login`. The filter on the screen does take a part (read).

6. **`update` exits with 0 and gives no error when main has diverged and so was not brought up to date.** Against entry 22 (`INTENT.md:51`). Code: `src/mainline.rs:287` counts `Blocked` and `Unreachable`, but not `Diverged`. The checks `update_states` and `update_all` demand the 0 (`check/mainline.py:136`, `:271`). Sure, ran. The text and the JSON do say `diverged`.

7. **The README says that `new` stops and makes nothing if origin does not answer; it goes on from the last known main and says so.** `README.md:24` against `src/mainline.rs:350`, entry 15 (`INTENT.md:37`) and the check `new_offline` (`check/mainline.py:501`). Sure, ran.

8. **The check that tags and origin branches survive pruning asserts nothing.** `update_prunes_nothing` calls `held(r)` twice and drops the answer (`check/mainline.py:339`, `:341`). It is the only check for the pruning part of entry 23 (`INTENT.md:53`). Sure, ran: without `--no-prune` and `--no-prune-tags` (`src/mainline.rs:26`) the tag and the branch were deleted, and the check still passed. The program itself is right.

9. **The check that a restore overwrites nothing compares nothing.** The `refused` in `restore_refused` returns the exit code, the words and both snapshots, and nobody looks at them (`check/effects.py:456`). Against entry 8 (`INTENT.md:23`). Sure, ran: with a restore that spoils the file in its place and does not say what to do, this check, `restore_after_work` and `parent_is_a_file` all passed. It does fail when the restore replaces what is there, but only because its own clean-up then trips. The program itself is right.

10. **Repositories below any folder called `data` are not listed.** Against entry 16 (`INTENT.md:39`), `README.md:3` and `--help` (`src/main.rs:24`); `INTENT.md:74` excuses only cache folders. Code: `src/git.rs:14`, `:355`. The check `walk` tries only the other four names (`check/facts.py:65`). Sure, ran.

11. **There is a command `wtt keep WORKTREE` that nothing mentions.** It locks a worktree so that even `remove --force` refuses, and wtt has no command to undo it. Missing in `INTENT.md`, `README.md` and `--help` (`src/main.rs:23`). Code: `src/main.rs:130`, `:525`. No check uses it. Sure, ran.

12. **Errors of `new` print the path of the repository raw, so a strange folder name can control the terminal, also through a pipe.** Against entry 25 (`INTENT.md:57`). Code: `src/mainline.rs:391` (also `:396`, `:399`, `:402`), printed by `src/main.rs:108` without `plain`. The checks try such names only in other commands. Sure for `:391`, ran: an escape byte from the folder name came out. The other three: read.

13. **After a landing, `--json` says neither that nothing was pushed nor how far main is ahead, and the screen leaves out how far.** Against entry 11 (`INTENT.md:29`). Code: `src/mainline.rs:487`, `src/screen.rs:559`. The check `land_text` looks at the text only (`check/mainline.py:1087`). Sure: JSON ran, screen read. Whether the entry means these two as well is open.

14. **A merge that main has since taken back still counts as finished, so `clean` offers it although the work is not in main.** Against entry 13 (`INTENT.md:33`); `INTENT.md:70` records it. Code: `src/facts.rs:355`. The check `histories` demands it (`check/facts.py:390`, `:392`). Sure, ran.

15. **`make lint` fails on the code as it is, and its list of forbidden crates checks nothing.** `README.md:29` against `src/mainline.rs:8`, which `cargo fmt --check` rejects, and `Makefile:32`, which reads a `FORBIDDEN.md` that is not there. Sure: ran `cargo fmt --check`, read the rest.

16. **`new` adds a line to `.git/info/exclude` when nothing ignores `.github/worktrees`, and no document says so.** Missing at `INTENT.md:37` and `README.md:24`. Code: `src/mainline.rs:432`. The check `new_exclude` covers it (`check/mainline.py:546`). Sure, ran.

17. **`restore` also takes a name, a branch, REPO/NAME or a path, but the README and `--help` name only the ID.** `README.md:22` and `src/main.rs:31` against `src/main.rs:821`. The check `forms` states it (`check/effects.py:649`). Sure, ran. Harmless.

18. **The check `screen_facts` says that it compares the age, and does not.** Its sentence is at `check/screen.py:670`, what it compares at `:691`. Entry 16 (`INTENT.md:39`). Sure, read. `list_text` does compare the age, in the text output.

# The entries

| Entry | Holds | Checks about it | Would they notice |
|---|---|---|---|
| 1. A removed worktree can be brought back | Yes, but for reftable repositories, which refuse removal (`INTENT.md:78`) | `remove_and_restore`, `restore_parts`, `submodule`, `operations`, `other_shapes`, `nothing_lost`, `merge_autostash`, `short_reflogs`, `moved_repository` | Yes |
| 2. Nothing goes without being named | No: `data` (1), and the four caches of `INTENT.md:61` | `file_blockers`, `commit_blockers`, `operation_blockers`, `land_blocked`, `deinit_submodule`, `left_behind`, `caches` | Partly: `caches` demands the silence about `data` |
| 3. A worktree in use stays | Yes | `program_inside`, `busy`, `purge_in_use`, `land_blocked`, `land_program_comes`, `clean` | Yes |
| 4. Not knowing counts as a no | Yes | `unknown`, `busy_unknown`, `blockers`, `purge_in_use` | Yes |
| 5. `--force` gives up only what the trash keeps | Yes (another disk: read) | `blockers`, `program_inside`, `only_our_reason`, `remove_other_disk` | Yes |
| 6. An interruption loses nothing | Yes | `kill_remove`, `kill_restore`, `kill_any_time`, `land_killed`, `land_killed_writing`, `land_cherry_picked` | Yes |
| 7. The trash keeps things for 14 days | No: a removal does not purge (4). `--purge` and the sizes are right | `purge_by_age`, `purge_only_ours`, `purge_cut_off`, `nothing_lost` | Partly: `--purge` yes, but `purge_by_age` demands that a removal does not purge |
| 8. A restore overwrites nothing | Yes | `restore_refused`, `restore_after_work`, `parent_is_a_file`, `branch_held`, `branch_in_other_case`, `screen_trash` | Partly: `restore_refused` compares nothing (9); the others notice a branch that moved on, a parent that is a file, and a full folder in the way |
| 9. Landing merges and clears away | Yes, but for the two hooks (`INTENT.md:63`) | `land_event`, `land_shapes`, `land_settings`, `land_main_elsewhere`, `land_origins`, `land_hooks`, `screen_land` | Yes |
| 10. A failed landing changes nothing | Yes | `land_conflict`, `land_in_the_way`, `land_main_elsewhere`, `land_signed` | Yes |
| 11. Nothing is ever pushed | Partly: nothing is pushed and the text says it all, but `--json` and the screen do not (13) | `land_event`, `land_text` | Partly: a push and the text yes, `--json` and the screen no |
| 12. `clean` takes only finished ones, when told to | Yes | `clean`, `screen_clean`, `nothing_lost` | Yes |
| 13. "Finished" means in main | Partly: a merge that was taken back counts (14) | `histories`, `diverged`, `partial_clone`, `other_states` | Partly: `histories` demands that a merge taken back counts; the rest yes |
| 14. Main only moves forward | Yes | `update_event`, `update_states`, `update_in_the_way`, `update_held`, `update_locked`, `update_all`, `screen_update` | Yes |
| 15. A new worktree starts from an up to date main | Partly: `.env` comes from the main checkout, with its edits (2) | `new_event`, `new_taken`, `new_names`, `new_stops`, `new_offline`, `new_exclude`, `new_hook`, `screen_new` | Partly: all but the `.env` |
| 16. All worktrees are in one list | No: not those below `data` (10), nor those of `INTENT.md:73` | `lists_all`, `walk`, `broken`, `list_text`, `ahead_behind`, `size`, `current_folder`, `bare`, `screen_facts` | Partly: none has a repository below `data` |
| 17. Looking changes nothing | Yes | `writes_nothing`, `partial_clone`, `diff` | Yes |
| 18. Go by a part of the name | No: `go` wants the whole name (5). Changing the folder works | `go`, `go_odd`, `shell`, `screen_shell`, `screen_filter` | Partly: changing the folder yes, but `go` demands that a part is refused |
| 19. An unclear name is never guessed at | Yes | `go`, `forms`, `diff_shapes`, `both_copies` | Yes |
| 20. The daily work from one screen | Yes, read only: there is no terminal here | `screen_event`, `screen_diff`, `screen_remove`, `screen_trash`, `screen_new`, `screen_clean`, `screen_land`, `screen_update`, `screen_filter`, `screen_enter`, `screen_leaves`, `screen_leaves_busy` | Yes |
| 21. See what a worktree changed | Yes | `diff`, `diff_shapes`, `screen_diff` | Yes |
| 22. Scripts can use every command | Partly: `update` exits with 0 when main has diverged (6) | `usage`, `forms`, `fields`, `update_states`, `update_all`, and all that use `answer` (`check/lib.py:188`) | Partly: `update_states` and `update_all` demand that 0; `keep` has no check |
| 23. The user's git settings hold | Yes | `land_settings`, `land_signed`, `update_filter`, `update_ssh`, `update_prunes_nothing` | Partly: drivers, filters, signing and ssh yes, pruning no (8) |
| 24. A remote cannot hang wtt | Yes | `update_hangs`, `update_ssh` | Yes |
| 25. The output is safe to read and to pipe | Partly: errors of `new` print a folder name raw (12). The colours are read only | `look_meaning`, `look_plain`, `look_effects`, `list_text`, `update_text`, `screen_look_meaning`, `screen_look_plain`, `screen_sizes` | Partly: colours yes, strange names only in the list, `diff`, `remove` and the screen |

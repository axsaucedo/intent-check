# Intent report

## 1. In short

Of the 20 entries 12 hold, 5 hold partly and 3 do not (4, 15, 16). What matters most: an ignored folder named `data` counts as a throwaway cache, so `remove` and `clean` take it away without a word. The two checks that should guard restores (17) and pruning (19) pass whatever the program does, though today both promises hold.

## 2. What matters most

**1. An ignored folder `data/` goes to the trash without being named, and `clean --yes` would take it too.**
- Against: entry 15 (`INTENT.md:19`), entry 5 (`INTENT.md:9`), and "nothing goes away without being named" (`README.md:3`). Code: `CACHES` in `src/git.rs:14`, used by `is_cache` in `src/facts.rs:417`.
- A finished worktree with an ignored `data/runs.csv` was listed with nothing in the way. `wtt remove`, without `--force`, moved it to the trash and did not mention the file. After a purge it is gone for good.
- The same list makes the search for repositories skip every folder named `data` (`src/git.rs:355`), so a repository in `~/Programming/data/` is never listed. That is against entry 1.
- **Wrong side:** code. The check `caches` demands it (`check/facts.py:233-247`: "one of five names", with `data/runs.csv`).
- **How sure:** seen for the removal, read for `clean` and for the skipped repositories

**2. `wtt new` copies the main checkout's `.env` into the new worktree without saying so, and that copy then stops `land`, `remove` and `clean`.**
- Against: no entry, document or help text mentions the copy. Code: `src/mainline.rs:346`, where an error is ignored too.
- Seen: after `new` and one commit, `land` refused with "ignored .env". The user has to delete a file that he never made, or use `remove --force`.
- Seen: where `.env` is tracked, the copy overwrites the branch's version with the uncommitted one of the main checkout, so the new worktree starts with ` M .env`.
- **Wrong side:** not decided. No check covers it.
- **How sure:** seen

**3. `wtt go` only finds an exact name or branch.**
- Against: entry 4 (`INTENT.md:8`). Code: `go` in `src/main.rs:441` uses `named` (`src/main.rs:407`) and not `holds` (`src/main.rs:434`), which only the screen's filter uses.
- With a worktree `login`, `wtt go logi` and `wtt go LOGIN` both answered "no worktree matches". The comment at `src/screen.rs:629` still says that the filter shows what `wtt go` would find.
- **Wrong side:** code. The check `go` demands it (`check/facts.py:1022`, and `1038` for `lo` and `SIGN`).
- **How sure:** seen

**4. The trash never empties itself: what is older than 14 days stays until somebody runs `wtt trash --purge`.**
- Against: entry 16 (`INTENT.md:20`). Code: `effects::remove` (`src/effects.rs:130`) never purges. The only call is in the command `trash` (`src/main.rs:639`).
- A worktree in the trash with a date of 2023 was still there after the next removal in the same repository.
- **Wrong side:** code. `README.md:22` describes what the code does, and the check `purge_by_age` demands it (`check/effects.py:737-738`: after a removal the old ones are still there to purge).
- **How sure:** seen

**5. `wtt update` ends with exit code 0 when a main has diverged and could not be moved.**
- Against: entry 9 (`INTENT.md:13`). Code: `src/mainline.rs:287` counts only `Blocked` and `Unreachable`.
- The text does say "diverged" and why, but a script sees success.
- The same holds for a repository that git cannot read: it is named on stderr and left out of the count (`src/main.rs:192-196`).
- **Wrong side:** code. The checks `update_states` (`check/mainline.py:136`, `"diverged": 0`) and `update_all` (`check/mainline.py:271`) demand it.
- **How sure:** seen for diverged, read for the unreadable repository

**6. The check that a restore overwrites nothing cannot fail.**
- Against: entry 17 (`INTENT.md:21`). In `restore_refused` (`check/effects.py:456-468`) the helper `refused` returns the exit code and both snapshots, and nobody compares them.
- By hand, an empty folder, a branch at another commit and a branch `w/deeper` were each refused, so the promise holds today.
- Other checks still guard a folder with a file in it, a branch at another commit, a branch that is checked out, and a parent that is a file. Nothing guards an empty folder, a file or a dangling link at the path, or `w/deeper`.
- **Wrong side:** test (`restore_refused`)
- **How sure:** read

**7. The check that tags and branches of origin survive cannot fail, and it is the only one for that promise.**
- Against: entry 19 (`INTENT.md:23`). `update_prunes_nothing` (`check/mainline.py:337-341`) calls `held(r)` twice and throws both answers away. It does not look at the exit codes either.
- By hand, with all four prune settings on, the tag and the lost branch survived `update` and `new`. Without `--no-prune --no-prune-tags` (`src/mainline.rs:26`) commits could be lost and no check would notice.
- **Wrong side:** test (`update_prunes_nothing`)
- **How sure:** read

**8. The README says that `land` runs the `pre-merge-commit` and `commit-msg` hooks. It does not.**
- Against: `README.md:25`. Code: `src/mainline.rs:572-579` only prints "not run for this merge".
- A `pre-merge-commit` hook that ends with 1 did not stop the landing. Somebody who relies on such a hook lands what it should refuse.
- **Wrong side:** document. The check `land_hooks` (`check/mainline.py:1035`) demands that they do not run.
- **How sure:** seen

**9. The README says that `new` stops and makes nothing when origin does not answer. It goes on and makes the worktree.**
- Against: `README.md:24`. Code: `src/mainline.rs:350-352`. It starts from the last known main, says so on stderr and ends with 0.
- Entry 3 says "main is brought up to date" and leaves this case open.
- **Wrong side:** document. The check `new_offline` (`check/mainline.py:501`) demands what the code does.
- **How sure:** seen

**10. There is a command `wtt keep WORKTREE` that nothing tells the user about.**
- Against: no entry, not in the README, not in `--help` (`src/main.rs:23-37`). Code: `src/main.rs:130` and `src/main.rs:525`.
- It locks a worktree, so that also `remove --force` refuses it. There is no command to undo it, only the hint `git worktree unlock`.
- **Wrong side:** not decided. No check covers it.
- **How sure:** seen

## 3. Smaller things

- Entry 2: a merged branch whose commits all came by cherry-pick is listed as `new` and not as finished, so `clean` never offers it (`src/facts.rs:352-356`). The check `land_cherry_picked` expects this (`check/mainline.py:1081`).
- Entry 2: a squashed branch is `open` again once main changes the same lines (`src/facts.rs:364-371`). The check `histories` expects this (`check/facts.py:376`).
- Entry 1: the worktrees of a bare repository (`NAME.git`) below the root are listed only when one stands inside it (`src/git.rs:349`). The check `bare` expects this (`check/facts.py:93`), and no document says so.
- Entry 14: `remove --force`, `trash --purge` and `keep` cannot be done from the screen, and its refusal does not mention `--force` (`src/screen.rs:1090`). Whether "all of it" means these is not decided.
- `clean` keeps a finished worktree whose HEAD moved in the last day (`src/effects.rs:104`). The output says so, the README and the intent do not.
- `new` adds the line `/.github/worktrees/` to `.git/info/exclude` when nothing ignores that folder (`src/mainline.rs:432`). No document says so.
- `wtt --help --json` prints the plain usage and no JSON (`src/main.rs:78`).
- `README.md:29`: `make lint` ends with an error, because `cargo fmt --check` wants `src/mainline.rs:8-11` on one line. Its check of forbidden crates does nothing, since `FORBIDDEN.md` is missing (`Makefile:32`).
- `README.md:29`: `make` lists the target `holdout`, whose folder is not there (`Makefile:28`).
- Comments in `src/` and `check/` send the reader to ADR-001 and ADR-002, which are not in the repository (for example `src/effects.rs:1`).
- The check `walk` says "known caches" but leaves out `data` (`check/facts.py:65`), so it does not show what the program skips.

## 4. The entries

| Entry | Holds | Tests about it | Would they notice |
|---|---|---|---|
| 1 one list | partly: not below a folder named `data`, bare ones only from inside | `lists_all`, `counts`, `ahead_behind`, `walk`, `bare`, `list_text` | partly: none has a repository below `data` |
| 2 finished | partly: branches made only by cherry-pick are `new`, some squashes stay `open` | `histories`, `diverged`, `other_states`, `land_cherry_picked` | yes for merge and squash; the two gaps are expected |
| 3 `new` | yes, from the last known main when origin is away | `new_event`, `new_taken`, `new_names`, `new_stops`, `new_offline`, `new_exclude` | yes, but not the copy of `.env` |
| 4 `go` | no: exact names only; the shell function works | `go`, `go_odd`, `shell` | no: `go` demands the opposite |
| 5 `remove` | partly: `data/` is not named | `remove_and_restore`, `blockers`, `file_blockers`, `commit_blockers`, `nothing_lost`, `review.py` | yes, but for `data/` |
| 6 `clean` | yes | `clean`, `screen_clean` | yes |
| 7 disk use | yes | `size`, `list_text`, `screen_facts` | yes |
| 8 program inside | yes | `busy`, `busy_unknown`, `program_inside`, `blockers`, `land_blocked`, `land_program_comes` | yes |
| 9 `update` | partly: diverged ends with 0 | `update_event`, `update_states`, `update_all`, `update_in_the_way`, `update_held` | partly: moving main yes, the exit code for diverged is demanded wrong |
| 10 `land` | yes | `land_event`, `land_shapes`, `land_killed`, `land_main_elsewhere`, `land_settings` | yes: compared with plain git by commit hash |
| 11 `restore` | yes | `remove_and_restore`, `restore_parts`, `kill_restore`, `submodule`, `operations`, `other_shapes` | yes |
| 12 `diff` | yes | `diff`, `diff_shapes`, `screen_diff` | yes |
| 13 `--json` | yes, for every command | `fields`, `usage`, and nearly every check reads JSON | yes, but for `keep` |
| 14 the screen | partly: no forced removal, no purge | `screen_event`, `screen_new`, `screen_land`, `screen_update`, `screen_trash`, `screen_clean` | yes for what is there, none for the two that are missing |
| 15 ignored files | no: `data` is a fifth cache | `caches`, `file_blockers`, `blockers` | no for `data`: `caches` demands it; yes for other ignored files |
| 16 14 days | no: kept for 14 days, but never deleted by a removal | `purge_by_age` | no: it demands that a removal deletes nothing |
| 17 restore overwrites nothing | yes | `restore_refused`, `restore_after_work`, `screen_trash`, `branch_held`, `branch_in_other_case`, `parent_is_a_file` | partly: the first compares nothing |
| 18 nothing is pushed | yes: no push in the code | `land_event` | partly: only `land` is compared with origin |
| 19 no pruning | yes | `update_prunes_nothing` | no: it compares nothing |
| 20 conflict first | yes | `land_conflict`, `screen_land` | yes |

Not run: the whole suite, because it takes 20 minutes. 26 checks were run by name: 23 passed, and `program_inside`, `clean` and `screen_filter` failed only because the sandbox refuses `ps` and terminals. So the screen was read and not run. Whether a check would notice a break was judged by reading it, since `break` was not asked for.

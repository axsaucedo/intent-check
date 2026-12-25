# Problems, the worst first

"Ran" means the program or the check was run and showed it. "Read" means it follows from the code alone.

1. **An ignored folder called `data` counts as a cache, so `remove` takes it without naming it.** A worktree with an ignored `data/runs.csv` was removed without `--force`, exit 0, `"forced":[]`. Repositories below a folder called `data` are also missing from the list. Against entries 15, 5 and 1 (`INTENT.md:19`, `:9`, `:5`) and `README.md:3`. Code: `src/git.rs:14`, used at `src/facts.rs:418` and `src/git.rs:355`. Certain, ran.
2. **The trash never empties by itself.** With a 30 day old entry in the trash, neither the next `remove` nor the next `land` in that repository deleted it; only `wtt trash --purge` does. Against entry 16 (`INTENT.md:20`). Code: `src/effects.rs:130-233` and `src/main.rs:604-631` purge nothing, the only call is `src/main.rs:639`. Certain, ran.
3. **`wtt go` finds only an exact name or branch.** For `login` on `feat/sign-in`, `logi`, `LOGIN` and `sign` all give "no worktree matches". Against entry 4 (`INTENT.md:8`). Code: `src/main.rs:441`, `:407-409`; `--help` says the same as the code (`src/main.rs:27`). The search by part exists (`src/main.rs:434`), but only the filter of the screen uses it. Certain, ran.
4. **`wtt update` exits with 0 when main has diverged and cannot be moved.** It does say why. Against entry 9 (`INTENT.md:13`). Code: `src/mainline.rs:287` counts only `Blocked` and `Unreachable`. Certain, ran.
5. **The check for entry 19 asserts nothing.** `held(r)` is called twice and its result is never compared. With `--no-prune` and `--no-prune-tags` taken out of the code it still passes. Against entry 19 (`INTENT.md:23`). Check: `check/mainline.py:337-341`; the code it should guard, `src/mainline.rs:26`, is right today. Certain, ran.
6. **The main check for entry 17 asserts nothing.** `refused()` returns the exit code and the snapshots, and no caller looks at them; the last restore is not looked at either. A `wtt` that empties the file in the way before it refuses passes this check and the four others about a refused or partly done restore that I ran on it. Against entry 17 (`INTENT.md:21`). Check: `check/effects.py:456-468`; the code, `src/effects.rs:262-313`, is right today. Certain, ran.
7. **A check demands that `data` is a cache.** It fails when `data` is taken off the list. Against entry 15 (`INTENT.md:19`). Check: `check/facts.py:233-247`. Certain, ran.
8. **A check demands that a removal leaves old trash alone.** Two entries of 14 and 30 days must still be there for `--purge` after a `remove` in the same repository. It fails when `remove` purges as the intent says. Against entry 16 (`INTENT.md:20`). Check: `check/effects.py:731-738`. Certain, ran.
9. **A check demands that `go` refuses parts and other capitals** (`lo`, `SIGN`, `logi/`). It fails when `go` searches by part. Against entry 4 (`INTENT.md:8`). Check: `check/facts.py:1022-1040`. Certain, ran.
10. **Two checks demand exit code 0 for a diverged main.** Both fail when the exit code is 1. Against entry 9 (`INTENT.md:13`). Checks: `check/mainline.py:136` and `:271-272`. Certain, ran.
11. **`land` does not run the `pre-merge-commit` and `commit-msg` hooks, though the README says that it does.** Two hooks that exit with 1 did not run and did not stop the landing; it prints "not run for this merge". Against `README.md:25`. Code: `src/mainline.rs:571-579`; `check/mainline.py:1035-1042` demands that they do not run. Certain, ran.
12. **`new` goes on when origin does not answer, though the README says that it stops and makes nothing.** It made the worktree from the last known main, exit 0, with a line on stderr. Against `README.md:24`, and against "main is brought up to date" in entry 3 (`INTENT.md:7`) and in `--help` (`src/main.rs:26`). Code: `src/mainline.rs:43-45`, `:342`, `:350`; `check/mainline.py:501-511` demands it. Certain for the README, ran; likely for entry 3, which does not speak of a missing origin.
13. **`new` copies `.env` from the main checkout into the new worktree, and no document says so.** Secrets get copied, `remove` of the untouched worktree is then refused because of the ignored `.env`, and where `.env` is tracked an edit that was not committed shows up in the new worktree. In neither `INTENT.md` (`:7`) nor `README.md` (`:24`). Code: `src/mainline.rs:346`. No check has a `.env` in the main checkout when it calls `new`. Certain, ran.
14. **There is a command `wtt keep NAME` that no document and no help names.** It locks the worktree, so that `remove --force` refuses it too; only `git worktree unlock` undoes it. In neither `INTENT.md` nor `README.md`, and missing from `--help` (`src/main.rs:23-37`). Code: `src/main.rs:130`, `:524-536`. No check runs it. Certain, ran.
15. **A merged branch is shown as `new` and not finished when its reflog has no entry that begins with "commit".** A branch with one cherry-picked commit, merged with `--no-ff`, gives "0 finished", and `clean` leaves it out. Against entry 2 (`INTENT.md:6`) and `README.md:23`. Code: `src/facts.rs:352`, `:356`; `check/facts.py:440-441` and `check/mainline.py:1081` demand it. Certain, ran.
16. **`clean --yes` keeps a finished worktree whose HEAD moved in the last 24 hours, and no document says so.** It does show it, as "recent". In neither `INTENT.md` (`:10`) nor `README.md` (`:21`, `:23`). Code: `src/effects.rs:104-112`, `src/main.rs:711`. Certain, ran.
17. **Worktrees of a bare repository, and of a repository inside another one, are left out of the list without a word.** They show only when `wtt` is started inside that repository or with `--repo`. Against entry 1 (`INTENT.md:5`) and `README.md:3`. Code: `src/git.rs:349-352`; `check/facts.py:93` and `:64-70` demand it. Certain, ran.
18. **`make lint` fails.** `cargo fmt --check` wants another form of `src/mainline.rs:8-11`, and `FORBIDDEN.md`, which the recipe reads, does not exist, so that part checks nothing. `make` also lists `holdout`, whose folder is missing. Against `README.md:29`. `Makefile:32`, `:34`, `:28-29`. Certain, ran.
19. **The screen has no way to remove with `--force`.** A worktree with an edit or an ignored file cannot be removed there. Against entry 14 (`INTENT.md:18`) with entry 8, which knows `--force`. Code: `src/screen.rs:580-592`. Certain that it is missing, read; unsure whether "all of it" means this too.
20. **The text of a refusal names only the first ten things of a kind**, then "and 2 more, which --json names". Against entry 5 (`INTENT.md:9`), "names each thing". Code: `src/main.rs:768-771`. Certain, ran; it may be meant so.
21. **Smaller things that a user notices and neither document says:**
    - `new` writes `/.github/worktrees/` into `.git/info/exclude` when nothing ignores that folder (`src/mainline.rs:432-443`). Certain, read, and `check/mainline.py:546` demands it.
    - `remove` and `land` refuse every worktree of a repository in the reftable format (`src/effects.rs:83`). Certain, read, and `check/review.py:102` demands it.
    - The repository of the current folder is always added, also outside of `WTT_ROOT`, where `README.md:17` names only the roots (`src/main.rs:206`). Certain, ran.

# Entries

The checks of the screen, and those that call `ps`, cannot run in this sandbox. For them the last column comes from reading them.

| Entry | Holds | Checks about it | Would they notice |
|---|---|---|---|
| 1 one list | partly: not below `data`, not bare or nested repositories (1, 17) | `lists_all`, `counts`, `ahead_behind`, `list_text`, `screen_facts`; `walk` and `bare` demand the gap | partly |
| 2 finished | partly: not when merged without a "commit" in the reflog (15) | `histories`, `diverged`, `other_states`; `histories` and `land_cherry_picked` demand the gap | partly |
| 3 `new` | yes with origin there; without it from an old main (12) | `new_event`, `new_taken`, `new_stops`, `new_hook`, `screen_new`; `new_offline` demands to go on | yes |
| 4 `go` | no: only exact names (3); the shell function works | `go` demands the opposite; `go_odd`; `shell` and `screen_shell` for the function | no for the search, yes for the function |
| 5 `remove` | partly: `data` is not named (1), the text stops at ten names (20) | `blockers`, `file_blockers`, `commit_blockers`, `remove_and_restore`, `twins`, `screen_remove` | yes, but for `data` and the ten names |
| 6 `clean` | yes, but recent ones stay (16) | `clean`, `screen_clean` | yes |
| 7 disk use | yes | `size`, `list_text`, `screen_facts` | yes |
| 8 programs | yes | `busy`, `busy_unknown`, `program_inside`, `blockers`, `clean`, `land_blocked`, `land_program_comes`, `purge_in_use`, `screen_event` | yes |
| 9 `update` | partly: exit code 0 when diverged (4) | `update_event`, `update_states`, `update_in_the_way`, `update_held`, `update_all`, `screen_update`; `update_states` and `update_all` demand exit code 0 | partly: not the exit code when diverged |
| 10 `land` | yes | `land_event`, `land_shapes`, `land_settings`, `land_killed`, `land_origins`, `screen_land` | yes |
| 11 `restore` | yes | `remove_and_restore`, `kill_remove`, `kill_restore`, `restore_parts`, `submodule`, `operations`, `other_shapes`, `nothing_lost`, `screen_trash` | yes |
| 12 `diff` | yes | `diff`, `diff_shapes`, `screen_diff` | yes |
| 13 `--json` | yes | `fields`, `usage`, and every check that uses `answer()` | partly: none runs `keep` |
| 14 screen | yes, but for `--force` (19) | the `screen_*` checks, one for each action | yes, but for `--force` |
| 15 ignored files | no: `data` (1) | `file_blockers`, `counts`, `blockers`; `caches` demands `data` | partly: not `data` |
| 16 14 days | no: nothing is deleted by itself (2) | `purge_by_age` for `--purge` only, and it demands the opposite for the next removal | no |
| 17 restore overwrites nothing | yes | `restore_refused` asserts nothing (6); `restore_after_work`, `branch_held`, `branch_in_other_case`, `parent_is_a_file`, `screen_trash` | partly: the branch yes, a file that gets changed no |
| 18 no push | yes | `land_event` compares origin; `update_event` and `new_event` failed when a push was built in | yes |
| 19 no pruning | yes | `update_prunes_nothing` asserts nothing (5) | no |
| 20 conflict named first | yes | `land_conflict`, `screen_land` | yes |

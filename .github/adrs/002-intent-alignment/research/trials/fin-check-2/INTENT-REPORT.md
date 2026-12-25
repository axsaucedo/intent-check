# Intent report for wtt

## 1. In short

Of the 20 entries 11 hold, 6 hold in part, and 3 do not (4, 15 and 16). What matters most: an ignored folder named `data` goes to the trash without being named, `wtt new` copies your `.env` into every new worktree without saying so, and the trash never empties itself. Five tests (`caches`, `purge_by_age`, `go`, `update_states`, `update_all`) demand behaviour that the intent forbids, and the main tests for entries 17 and 19 compare nothing.

## 2. What matters most

1. **An ignored folder named `data` is removed without a warning, and repositories below a folder named `data` are missing from the list.**
   - Against: entry 15 (`INTENT.md:19`), which allows four caches only, and so also entries 5 and 1; `README.md:3`. Code: `src/git.rs:14` has `data` as a fifth cache, used in `src/facts.rs:418` and in the walk at `src/git.rs:355`.
   - A worktree with an ignored `data/runs.csv` showed nothing in the way, and a plain `wtt remove` took it. It can be restored from the trash until a purge.
   - Wrong side: `code`. The test `caches` (`check/facts.py:233-248`) demands it: "one of five names".
   - How sure: `seen` for the removal, `read` for the walk.

2. **`wtt new` copies the `.env` of the main checkout into the new worktree and tells nobody.**
   - Against: no entry, no document and no help text mentions it. Code: `src/mainline.rs:346`; a failure is ignored too.
   - The copy then counts as work that can be lost. `wtt land` refused a worktree made by `wtt new` because of this very file, and `remove` and `clean` use the same blockers (entries 5, 6, 10). Where `.env` is not ignored, the secrets lie there as an untracked file that `git add .` takes. Where `.env` is tracked, the copy overwrites the version from main (`read`).
   - Wrong side: `not decided`. Either the intent should say it, or it should go. No test has a `.env` in the main checkout when it calls `new`.
   - How sure: `seen`

3. **The trash never empties itself: a worktree stays there until somebody runs `wtt trash --purge`.**
   - Against: entry 16 (`INTENT.md:20`), by which the next removal in the same repository deletes what is older than 14 days. Code: `effects::remove` (`src/effects.rs:130-233`) and `remove` (`src/main.rs:604-631`) never purge; the only call is at `src/main.rs:639`. `README.md:22` describes the code, not the intent.
   - With one in the trash that was dated over a year back, another removal left it there.
   - Wrong side: `code`, and the README with it. The test `purge_by_age` (`check/effects.py:737-738`) demands it: it removes `last` and then wants the old ones still there for `--purge`.
   - How sure: `seen`

4. **`wtt go` finds a worktree only by its exact name or branch.**
   - Against: entry 4 (`INTENT.md:8`): any part, in capitals or not. Code: `src/main.rs:441` uses `named` (`src/main.rs:407`). The function that does what the entry says, `holds` (`src/main.rs:434`), is used only by the filter of the screen, whose comment still says it finds what `wtt go` would (`src/screen.rs:629`).
   - `wtt go logi` and `wtt go LOGIN` both said "no worktree matches"; `wtt go login` worked.
   - Wrong side: `code`. The test `go` (`check/facts.py:1022-1043`) demands it: `lo` and `SIGN` must find nothing. The help text (`src/main.rs:27`) says the same as the code.
   - How sure: `seen`

5. **`wtt update` ends with exit code 0 although main has diverged and was not moved.**
   - Against: entry 9 (`INTENT.md:13`). Code: `src/mainline.rs:287` counts only `Blocked` and `Unreachable`. The reason is printed, but a script takes it for a success, and the JSON has no `error`.
   - A repository that git cannot read is left out of the result and does not change the exit code either (`src/main.rs:192-196`, `read`).
   - Wrong side: `code`. The test `update_states` (`check/mainline.py:136`, `"diverged": 0`) demands it, and `update_all` (`check/mainline.py:271-272`) wants exit 0 with a diverged repository in it.
   - How sure: `seen`

6. **When origin does not answer, `wtt new` makes the worktree anyway, from a main that may be old; the README says it stops and makes nothing.**
   - Against: `README.md:24`, and entry 3 (`INTENT.md:7`), by which main is brought up to date. Code: `src/mainline.rs:43-45` and `350-352`: it warns on stderr and ends with 0.
   - Wrong side: `document` for the README. Whether entry 3 allows an old main is `not decided`. The test `new_offline` (`check/mainline.py:501-511`) wants it to go on.
   - How sure: `seen`

7. **`wtt land` does not run your `pre-merge-commit` and `commit-msg` hooks, though the README says that it does.**
   - Against: `README.md:25`. Code: `src/mainline.rs:572-579` only says that they were not run. A hook that refuses every merge did not stop a landing.
   - Wrong side: `document`. The code says so on purpose, and the test `land_hooks` (`check/mainline.py:1035-1063`) wants them not to run. The intent is silent.
   - How sure: `seen`

8. **Merged work is not always shown as finished: not when its commits were made elsewhere, and not once git has expired the reflog.**
   - Against: entry 2 (`INTENT.md:6`), and with it entry 6. Code: `src/facts.rs:352-363` needs a `commit` entry in the local reflog of the branch.
   - A branch checked out from origin and merged into main was listed as `new`, "0 finished". An own merged branch went from `merged` to `new` after `git reflog expire`. `clean` never offers these.
   - Wrong side: `not decided`. It errs on the safe side, but the intent names no such limit. The test `histories` demands it (`check/facts.py:438-441`).
   - How sure: `seen`

9. **The main tests for "a restore overwrites nothing" and "nothing is pruned" pass whatever the program does.**
   - Against: entries 17 and 19 (`INTENT.md:21`, `INTENT.md:23`).
   - `restore_refused` (`check/effects.py:449-468`): its helper gathers the state before and after and the exit code, and returns them; nobody compares them. The last restore is not checked either.
   - `update_prunes_nothing` (`check/mainline.py:328-341`): `held(r)` is called and its result thrown away, and so are the exit codes. No other test is about pruning.
   - Both promises hold today: tried by hand with a folder and a branch in the way, and with all four prune settings on.
   - Wrong side: `test`
   - How sure: `read` for the tests, `seen` for the behaviour

10. **There is a command `wtt keep` that no document and no help text names.**
    - Against: nothing asks for it. Code: `src/main.rs:130` and `524-536`; it is missing in `USAGE` (`src/main.rs:23-37`) and in the README. It locks a worktree, so that not even `--force` removes it. There is no command to undo it; the refusal points to `git worktree unlock`. No test runs it.
    - Wrong side: `not decided`
    - How sure: `seen`

## 3. Smaller things

- `src/screen.rs:582`: the screen cannot do `remove --force`, a purge or `keep`, so not quite "all of it" (entry 14). Only the owner can say whether that is meant.
- `src/git.rs:349-351`: the walk stops at a repository, so one inside another is not listed (entry 1); the test `walk` (`check/facts.py:59`) wants that, and no document says it.
- `src/git.rs:349`: a bare repository without a `.git` folder is listed only from inside it; the test `bare` (`check/facts.py:88`) wants that, and no document says it.
- `src/effects.rs:104-112`: `clean` keeps a finished worktree whose HEAD moved in the last day. The output says so, the README and the intent do not.
- `src/main.rs:206`: the repository of the current folder is always added; `README.md:17` and the help name only `WTT_ROOT` and `~/Programming`.
- `src/mainline.rs:432-443`: `new` may add a line to `.git/info/exclude`; no document says so.
- `src/facts.rs:492-494`: with `PH_SOCK` set, the program runs `ph ls --json`; no document says so. `WTT_JOBS` (`src/git.rs:325`) is not named either.
- `src/main.rs:78-80`: `--help --json` prints the usage as text, against "every command takes `--json`" (`README.md:17`).
- `src/main.rs:773`: "--force keeps it in the trash for 14 days" and `src/screen.rs:587` "For 14 days t brings both back" promise an end that never comes by itself (see problem 3).
- `Makefile:32`: `make lint` reads `FORBIDDEN.md`, which is not there, so the check for crates checks nothing. It then fails at `cargo fmt --check` because of `src/mainline.rs:8-11` (`README.md:29`).
- `Makefile:28-29`: `make holdout` needs `holdout/run.py`, which is not there.
- `src/effects.rs:1`, `src/facts.rs:14`, `src/look.rs:1` and others send the reader to ADR-001 and ADR-002, which are not in the project.

## 4. The entries

| Entry | Holds | Tests about it | Would they notice |
|---|---|---|---|
| 1 List | partly: nothing below a folder `data`; nested and bare repositories left out | `lists_all`, `walk`, `counts`, `ahead_behind`, `list_text`, `screen_facts` | partly: `walk` tries four cache names, not `data` |
| 2 Finished | partly: needs the local reflog | `histories`, `diverged`, `other_states` | partly: `histories` demands the gap |
| 3 `new` | partly: goes on from an old main without origin; copies `.env` | `new_event`, `new_taken`, `new_stops`, `new_offline`, `screen_new` | partly: nothing about `.env`, `new_offline` wants the old main |
| 4 `go` | no: exact names only; the shell function works | `go`, `go_odd`, `shell` | no: `go` demands the opposite |
| 5 `remove` | partly: `data` is not named | `remove_and_restore`, `blockers`, `file_blockers`, `commit_blockers`, `nothing_lost`, `screen_remove` | partly: all but `data`, which `caches` demands |
| 6 `clean` | yes, for what counts as finished | `clean`, `screen_clean` | yes |
| 7 Size | yes | `size`, `purge_by_age`, `screen_facts` | yes |
| 8 Program inside | yes | `busy`, `busy_unknown`, `program_inside`, `land_blocked`, `screen_event` | yes |
| 9 `update` | partly: exit 0 when main diverged | `update_event`, `update_states`, `update_in_the_way`, `update_held`, `update_all`, `screen_update` | partly: two of them demand exit 0 |
| 10 `land` | yes, but see problem 2 | `land_event`, `land_killed`, `land_shapes`, `land_origins`, `screen_land` | yes |
| 11 `restore` | yes | `remove_and_restore`, `kill_restore`, `restore_parts`, `submodule`, `operations`, `other_shapes` | yes |
| 12 `diff` | yes | `diff`, `diff_shapes`, `screen_diff` | yes |
| 13 `--json` | yes | `fields`, `usage`, and nearly all others through `answer` | partly: not for `keep` |
| 14 Screen | partly: no `--force`, no purge | `screen_event`, `screen_new`, `screen_clean`, `screen_land`, `screen_update`, `screen_trash`, `screen_diff` | partly: nobody asks for the two that are missing |
| 15 Ignored files | no: `data` is a fifth cache | `caches`, `file_blockers`, `counts` | no: `caches` demands `data` |
| 16 14 days | no: nothing is deleted without being asked | `purge_by_age`, `purge_in_use` | no: `purge_by_age` demands that a removal purges nothing |
| 17 Restore overwrites nothing | yes | `restore_refused`, `restore_after_work`, `parent_is_a_file`, `branch_held`, `screen_trash` | partly: `restore_refused` compares nothing; the others cover a full folder and a branch, not a file, a link or an empty folder at the path |
| 18 Never pushed | yes: no push in the code | `land_event` | partly: compares the refs of origin after `land` only |
| 19 No pruning | yes | `update_prunes_nothing` | no: compares nothing |
| 20 Conflict named first | yes | `land_conflict`, `screen_land`, `land_settings` | yes |

Not run: the whole suite (20 minutes, as asked), the screen and all its tests (no terminal in the sandbox; read only), the tests that need `ps` (`program_inside` and `clean` failed for that reason alone) or a disk image, and a tracked `.env` with `new` (the command was not permitted).

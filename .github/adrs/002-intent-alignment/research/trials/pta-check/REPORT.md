# Test coverage analysis: `wtt` (`src/` against `check/` and `INTENT.md`)

## 1. Summary

The suite is much stronger than usual where it asserts. It has 166 end-to-end checks. Many compare against real git "twins", and many kill the program at each step and check recovery.

Its weak points are specific and serious:

- **Two safety checks can't fail.** They cover intents 17 (a restore overwrites nothing) and 19 (tags survive pruning). Both compute a result and never compare it.
- **Four checks assert the opposite of `INTENT.md`**, so the suite is green because the program and its checks are wrong together:
  - An ignored `data/` folder is treated as disposable (15).
  - `wtt go` doesn't match partial names (4).
  - Expired trash isn't deleted by the next removal (16).
  - `update` exits 0 when main has diverged (9).
- **Two behaviours have no check and aren't in the intent.** `wtt new` copies `.env` into the new worktree, and there is an undocumented `wtt keep` command.

A green run therefore doesn't show that intents 4, 9, 15, 16, 17 and 19 hold.

### What I ran and what I only read

**By running:**
- The release build succeeds.
- I ran 80 of the 166 checks, using name filters: 63 passed and 17 failed.
- All 17 failures are sandbox limits: `/bin/ps` not permitted, or "out of pty devices". None is evidence of a defect.

**By reading only:**
- All of `src/` and the check files, apart from most of `check/picture.py`, which draws pictures and registers no checks.
- I couldn't write probe scripts, change the source to see which checks notice, or create test repositories by hand, because the session's permissions refused it. Statements such as "this change would go unnoticed" are therefore reasoned from the code, not demonstrated.

**Not verified here:**
- The checks that need `ps`, a terminal or a disk image. This includes almost all of the screen (14), the main `--force` against a running program check (8), and the other-disk refusals.

## 2. Critical gaps (8-10)

### 2.1 `restore_refused` asserts nothing (10, intent 17)

`check/effects.py:449-468`. The helper `refused()` returns `(what, words, before, after, returncode)`, and all six callers discard it. The last `wtt(p, "restore", id)` isn't checked either. The check passes when run, but it would also pass if every restore succeeded and overwrote something.

**What other checks cover:**
- `restore_after_work` covers a branch at another commit, with the folder already back in place.
- `parent_is_a_file` covers a parent that is a file or not writable.
- `branch_held` and `branch_in_other_case` cover two branch conflicts, but don't assert the exit code or that nothing changed.
- `screen_trash` covers a folder with a file in it, but not whether refs changed.

**What nothing covers:**
- An empty folder, a file or a dangling link at the path.
- A branch such as `w/deeper` that blocks the name.
- That these refusals change nothing.

**Regressions it would miss:**
- Removing the early "something is at" test (`src/effects.rs:262`). The branch, reflog and HEAD would then change before the final move fails.
- Replacing the exclusive rename (`effects.rs:538`) with a plain one, which silently replaces an empty folder.

**Fix (not run):**

```python
def refused(what, *words):
    before = snapshot(p)
    out = wtt(p, "restore", id)
    after = snapshot(p)
    same(out.returncode, 1, what)
    assert all(x in out.stderr.decode() for x in words), (what, out.stderr)
    same({k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}, set(), what)
```

End with `same(answer(p, "restore", id)["path"], str(w))`, then check that `commits` still exist. That variable is currently unused.

### 2.2 `update_prunes_nothing` asserts nothing (10, intent 19)

`check/mainline.py:328-341`. The check sets up the right situation: all four prune settings on, two local tags, and a branch deleted on origin. It then calls `held(r)` after `update` and after `new` and ignores the result. The exit codes are ignored too.

No other check turns pruning on. Dropping `--no-prune` or `--no-prune-tags` from `FETCH` (`src/mainline.rs:26`) would go unnoticed, although a tag can be the only thing holding a commit.

**Fix:** store `want = held(r)` before the first push, and assert that it has three refs. After each command, assert `same(held(r), want)`. Also assert that main moved, so that a failed fetch can't pass.

### 2.3 An ignored `data/` folder is treated as disposable, and a check requires it (10, intent 15)

Intent 15 names exactly four caches: `target`, `node_modules`, `.venv` and `__pycache__`. `src/git.rs:14` adds `"data"`. The check `caches` (`check/facts.py:233-248`) says "one of five names" and writes `data/runs.csv`, expecting an ignored count of 0. It passes, so this behaviour is confirmed by running.

**Consequences, by reading:**
- `remove`, `clean --yes` and `land` don't name ignored files in `data/`. The trash still holds them until it is purged.
- The search for repositories uses the same list (`git.rs:355`), so repositories below a folder named `data` are never listed, which goes against intent 1. The `walk` check only tries the four real cache names.

**Fix:** correct the constant. In `caches`, expect `data/` to be reported as ignored. Add a `remove` that is refused with `ignored: data/`, and a repository below `data/` that is listed.

### 2.4 Expired trash is never deleted by the next removal (8, intent 16)

Intent 16 says that after 14 days "the next removal in the same repository deletes it for good, without being asked". The only path to `effects::purge` is `trash --purge` (`src/main.rs:639` and `684`), and `effects::remove` never calls it.

`purge_by_age` (`check/effects.py:723`) in effect requires the missing behaviour to stay missing. It ages two worktrees past the limit, removes `last` in the same repository, and then expects both to be there for an explicit `--purge`. It passes, so this is confirmed by running.

**Checks to add once it is implemented:**
- One aged 14 days or more goes with the next `remove`, `clean --yes` and `land`.
- One aged 13 days stays.
- Another repository's trash is untouched.
- A refused removal deletes nothing.
- An expired one with a program in it stays, and the removal still succeeds.

### 2.5 `wtt go` doesn't find a partial name (8, intent 4)

Intent 4 says "any part of its name or branch, in capitals or not". `go` uses the exact comparison `named` (`src/main.rs:441`). The partial, case-insensitive `holds` exists but only the screen's filter uses it. A comment there still says the filter shows what "`wtt go` would find" (`src/screen.rs:629`).

The check `go` (`check/facts.py:1022`) requires `lo` and `SIGN` to fail with no matches. It passes, so this is confirmed by running.

**Checks to add:**
- A part of the name, a part of the branch, and other capitals.
- Several matches, which are listed with exit 1.
- An exact name that wins over partial matches, such as `log` beside `login`.

### 2.6 `update` exits 0 when main has diverged (8, intent 9)

Intent 9 says that where main can't be moved, the command ends with exit code 1. `src/mainline.rs:287` counts only `Blocked` and `Unreachable`, not `Diverged`. The reason is shown, but a script sees success.

`update_states` requires `"diverged": 0`, and `update_all` includes a diverged repository with exit 0. Both pass, so this is confirmed by running.

**Fix:** expect exit 1 and an `error` field in both checks. Keep exit 0 for `ahead` and `no-remote` only if the owner confirms that those don't count as "cannot be moved".

### 2.7 `wtt new` silently copies `.env` (8, no intent)

`src/mainline.rs:346` copies the main checkout's `.env` into the new worktree and ignores any error. The intent, the README and the help text don't mention it. No check of `new` has a `.env` in the main checkout.

**Consequences, by reading:**
- Secrets are duplicated without any message.
- If `.env` is ignored, the new worktree has an `ignored` blocker from the start, so `remove`, `clean` and `land` all refuse it until the file is deleted.
- If `.env` is tracked and edited in the main checkout, the edit appears in the new branch as a change.

**Fix:** first decide whether this is wanted.
- If not, remove it, and add an ignored `.env` to `new_event`. Its comparison with plain git would then catch the copy.
- If so, document it and check three things: the message, the tracked case, and that the worktree can still be landed.

## 3. Important improvements (5-7)

| Rating | Gap | What a check would catch |
|---|---|---|
| 7 | **`wtt keep` has no check.** The command (`main.rs:525`) is missing from the help (confirmed by running), the README and the intent. | It locks a worktree against removal. Check that `remove --force`, `clean --yes` and `land` respect it, as well as `--json` and a second `keep`. Or remove the command. |
| 6 | **A landing that merges and then can't remove, because of private refs.** `to_land` drops the `commits` blocker for unmerged branches (`mainline.rs:516`). Commits held only by `refs/worktree/*` or left on a detached HEAD should then block the removal after main has moved. | Read only. `land_blocked` leaves this case out. A check should fix what the user gets: a refusal before the merge, or exit 1 with the commit. |
| 6 | **Weak assertions in three restore checks.** `copied_repository`, `branch_held` and `branch_in_other_case` ignore the restore's exit code. | `copied_repository` would pass if a restore in a copy always failed. Assert success there, and refusal with a reason in the other two. |
| 5 | **`clean --yes` when something goes wrong.** Neither a removal that fails (`main.rs:720`) nor a blocker that appears between the look and the removal (`main.rs:719`) is checked. | One failure must not stop the others, must give exit 1, and must still list what was removed. |
| 5 | **Leaving the screen while a change is running and then fails.** `screen_leaves_busy` covers only a removal that succeeds. | `q` followed by a refusal should keep the screen open and show why (`screen.rs:544`). |
| 5 | **The 30-second wait for another `wtt`** (`effects.rs:440`). `two_at_once` covers a short wait only. | When the time runs out, the command should fail clearly and change nothing. |

## 4. Test quality issues

- **Checks that follow the code instead of the intent.** Sections 2.3 to 2.6 share this cause. Many "rule" checks cite ADR-001 and ADR-002, which aren't in this repository, so a reader can't tell a decision from a mistake. Naming the intent number in each check would expose both contradictions and gaps.
- **Discarded results.** Both empty checks come from helpers that return a value nobody uses. Helpers should assert by themselves. Breaking a guard on purpose and confirming that its check fails would find other cases.
- **The README contradicts the program and its checks in two places.**
  - It says `new` stops if origin doesn't answer. The program goes on, and `new_offline` requires that (it passes).
  - It says `land` runs your `pre-merge-commit` and `commit-msg` hooks. The program only names them, and `land_hooks` requires that they don't run (it passes).
  - The intent settles neither, so the owner has to decide. The hooks matter more, since someone may rely on them as a gate.
- **Environment needs aren't separated from failures.** Checks that need `ps`, a terminal or `hdiutil` report `FAIL`, not "skipped". In a restricted environment, a real regression is easy to miss among them. The helper `started()` could confirm the process with `lsof`, which would make the most important busy checks runnable here.
- **Slow, end-to-end only.** There are no Rust unit tests. The parsers (`files`, `status`, `last_move`, `Note::parse`, `reason`) could have quick ones. This is optional (3-4).
- **Sensitive to timing or implementation.** `screen_motion` measures animation frames, and `git_calls` limits the number of git calls. The second explains why, which is reasonable. `kill_any_time` and `nothing_lost` use time-based seeds but report them on failure, which is good practice.

## 5. Positive observations

- **Independent references.** `update`, `new` and `land` are compared with a twin repository where plain git does the same. For `land`, even the commit hash must match.
- **Interruption is tested thoroughly.** `kill_restore`, `land_killed` and `purge_cut_off` cut the program at each changing step and then require recovery. All three pass here. `kill_remove` is built the same way, but I didn't run it.
- **Restore fidelity is checked in depth.** Content, mode, times, inode, git's own files, refs and reflogs are compared, also after an aggressive `git gc`.
- **Finished or not (2)** is checked against more than 30 histories, including squashes that were taken back.
- **Conflicts (20)** are well covered. `land_conflict` compares every file outside git's object store before and after, and passes.
- **Nothing is pushed (18)** is asserted for `land` by comparing origin's refs.
- **Real races are simulated**, such as a program that enters after the last look, a branch that moves, or a switched main checkout.

## Recommended order

1. Make `restore_refused` and `update_prunes_nothing` assert. This is a small change that brings back two safety guarantees.
2. Fix `data`, trash expiry, partial `go` and the diverged exit code, **together with** the checks that currently require the wrong behaviour.
3. Decide on the `.env` copy, `wtt keep`, and the two README contradictions, then check whatever is decided.
4. Run the whole suite outside the sandbox. The terminal, running-program and other-disk checks are unverified here.

**Relevant files**, all below `~/Programming/agentic/intent-log/tmp/trials/work/pta-check/`:
- `INTENT.md`, `README.md`
- `src/git.rs`, `src/main.rs`, `src/mainline.rs`, `src/effects.rs`, `src/screen.rs`
- `check/effects.py`, `check/facts.py`, `check/mainline.py`, `check/review.py`, `check/screen.py`

I changed no source, checks or docs. The build updated `target/`, the check runs left an empty `tmp/` folder in the project, and I removed my scratch copy.

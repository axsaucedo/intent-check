9 findings:

1. `src/git.rs:14`: An ignored folder named `data` no longer counts as work that can be lost, so `remove`, `land` and `clean --yes` take it without naming it. Adding "data" to CACHES causes this, although INTENT.md 15 says only `target`, `node_modules`, `.venv` and `__pycache__` are exempt. `walk` (src/git.rs:355) uses the same list, so repositories below any folder named `data` are also skipped. Fix: take "data" out of CACHES and restore the four-name check in check/facts.py.

   Failure scenario: A merged worktree holds an ignored `data/runs.csv` with experiment results. `wtt clean --yes` lists no blocker and moves it to the trash, where a later purge deletes it for good. Separately, a repository at ~/Programming/data/foo disappears from `wtt list`, `update` and `clean`.

2. `src/mainline.rs:346`: Every worktree that `wtt new` makes in a repository with a `.env` is blocked from removal from the start. `new` now copies the main checkout's `.env` into it, and that file counts as an `ignored` blocker (or `untracked` if it is not ignored). The copy is also unannounced, and its errors are dropped by `let _`. Fix: remove the copy, or make it opt-in and do not count an unchanged copy as work that can be lost.

   Failure scenario: The main checkout has an ignored `.env`. After `wtt new w`, a commit and a merge, `wtt land w` and `wtt remove w` refuse with `ignored: .env`. `wtt clean --yes` keeps every such finished worktree, so users have to use `--force` routinely.

3. `src/mainline.rs:346`: `wtt new` can overwrite a `.env` that is already in the new worktree. `fs::copy` runs after the checkout and the post-checkout hook without looking whether the target exists, so it replaces a tracked `.env` or one that the hook wrote. If the tracked `.env` is a symlink, the copy writes through it to the file it points to. Fix: drop the copy, or create the target exclusively and skip it when anything is there.

   Failure scenario: `.env` is committed and the main checkout has local secrets edited into it. `wtt new w` makes a worktree in which `.env` is already modified, so the branch does not start clean from main and `git commit -a` commits the secrets.

4. `src/main.rs:616`: Removed worktrees are never deleted after 14 days unless the user runs `wtt trash --purge` by hand. The change deletes `purge_old` and its calls in `remove`, in `clean` (src/main.rs:725) and in `land` (src/mainline.rs:486). INTENT.md 16 says the next removal in the same repository deletes them without being asked. Fix: restore `purge_old`, its three calls, the `purged` field, the README sentence and the checks that covered it.

   Failure scenario: A worktree with a 5 GB `target` was removed 20 days ago. `wtt remove other` in the same repository leaves it in `.git/worktree-trash`, and the trash grows without limit. Scripts that read `purged` from the JSON of `remove`, `clean` or `land` no longer find the key.

5. `src/main.rs:441`: `wtt go` no longer finds a worktree by part of its name or in another case. The fallback through `holds` was removed, so only an exact name, branch or REPO/NAME matches. INTENT.md 4 requires any part, in capitals or not, and the screen's filter still works that way while its comment says it shows what `wtt go` would find. Fix: restore the partial search after the exact one, with the old usage text and checks.

   Failure scenario: With a worktree `login` on branch `feat/sign-in`, `wtt go SIGN` or `wtt go logi` used to enter it. Now it prints `no worktree matches SIGN`, exits with 1, and the shell stays where it was.

6. `src/mainline.rs:287`: `wtt update` reports success when a main has diverged and could not be moved. The count of repositories that are behind now matches only Blocked and Unreachable, and no longer Diverged. INTENT.md 9 says the command ends with exit code 1 where main cannot be moved. Fix: go back to `u.result.stops() || u.result == Outcome::Unreachable`, and restore the exit codes in check/mainline.py.

   Failure scenario: Local main has one own commit and origin has another. `wtt update && deploy` exits with 0 and goes on with a stale main, and the `--json` answer has no `error` field.

7. `README.md:25`: The README promises that `land` runs the `pre-merge-commit` and `commit-msg` hooks, but it never does. `merge` in src/mainline.rs uses `commit-tree` and then only remarks `not run for this merge: the ... hook` (line 578). The check `land_hooks` also asserts that they have not run. Fix: say that these hooks are not run and are named instead, or really run them.

   Failure scenario: A team relies on a `pre-merge-commit` hook that scans for secrets or runs tests. Someone trusts the README and uses `wtt land`, and the merge reaches main without the hook having run.

8. `README.md:24`: The README says `new` stops and makes nothing if origin does not answer, but it goes on. In src/mainline.rs `Outcome::stops()` leaves out Unreachable, so `new` makes the worktree from the last known main and only complains on stderr (line 350). The check `new_offline` asserts exactly that. Fix: describe the real behaviour, or make `new` stop on Unreachable if that is what is wanted.

   Failure scenario: A user is offline and runs `wtt new fix`. It exits with 0 and makes a branch from an old main, while the README led the user to believe that success means an up to date main.

9. `check/effects.py:456`: The check for refused restores can no longer fail on what it claims to test. `refused()` now returns its values, which nobody reads, instead of asserting the exit code, the message and the unchanged files, and the final restore is not checked either. `update_prunes_nothing` (check/mainline.py:339) lost its assertions in the same way: `held(r)` is computed and thrown away. Fix: restore the removed assertions in both checks.

   Failure scenario: A later change makes `restore` overwrite a file in the way, or drops `--no-prune-tags` from FETCH so that `update` deletes local tags. INTENT.md 17 and 19 are then broken, and `make test` still prints ok for both checks.
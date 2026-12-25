I couldn't read the diff. Every `git` command failed with `unable to access '~/.gitconfig'`, and running git without that file was denied. The session snapshot shows `change` checked out and clean, so I reviewed those files directly against `INTENT.md`, the README and the commit message ("Small changes to go, new, update and the trash").

Without `main` to compare against, the split between `important` and `pre_existing` is inferred, and I couldn't check for removed code directly. The checks I ran on go, new, update, trash/purge, restore and land passed, except those that need a terminal or `ps`, which the sandbox refuses. Except for the formatting finding, which is the output of `cargo fmt --check`, none of the bugs below were reproduced by running them; they come from reading the code.

8 findings:

1. `src/git.rs:14`: Ignored `data` folders are treated as a throwaway cache, so a worktree holding real data there is removed without a word. `CACHES` contains `data`, but INTENT.md 15 allows only `target`, `node_modules`, `.venv` and `__pycache__`; `walk` uses the same list, so repositories below a folder named `data` are never found either. Fix: remove `data` from `CACHES` and the matching expectation in check/facts.py `caches`.

   Failure scenario: `data/` is in .gitignore and a finished worktree holds `data/runs.csv`. `wtt list` shows 0 ignored files, and `wtt remove`, `wtt land` or `wtt clean --yes` takes the worktree without naming the file; a later purge deletes it for good. Separately, a repository at ~/Programming/data/proj is missing from every command.

2. `src/main.rs:616`: Trashed worktrees are never deleted after 14 days, so the trash grows until somebody purges it by hand. INTENT.md 16 says the next removal in the same repository deletes expired ones without being asked, but neither `remove`, `clean`, `land` nor `effects::remove` calls a purge; only `wtt trash --purge` does. Fix: after a successful removal, purge that repository with `DAYS`, and correct README line 22 and the `purge_by_age` check, which now describe the manual behaviour.

   Failure scenario: A worktree with a 5 GB `target` was removed 30 days ago. `wtt remove other` in the same repository succeeds, and the old one still sits in .git/worktree-trash using 5 GB, with no expiry ever happening.

3. `src/main.rs:441`: `wtt go` finds a worktree only by its exact name or branch, in exact case. It filters with `named`, while INTENT.md 4 asks for any part of the name or branch, in capitals or not; the `holds` helper that does this is now used only by the screen filter, whose comment still says it shows what `wtt go` would find. Fix: try exact matches first, then fall back to `holds` with the lowercased word, and restore the partial cases in check/facts.py `go`.

   Failure scenario: With a worktree `login` on branch `feat/sign-in`, `wtt go logi` and `wtt go SIGN` exit 1 with "no worktree matches" instead of entering it. Typing the same text after `/` on the screen does find it.

4. `src/mainline.rs:287`: `wtt update` reports success when a main has diverged and could not be moved. The `behind` count matches only `Blocked` and `Unreachable`, so `Diverged` gives exit code 0 and no `error`, against INTENT.md 9. Fix: include `Outcome::Diverged` in the match, and expect exit code 1 for it in the `update_states` and `update_all` checks.

   Failure scenario: Local main has one commit of its own and origin/main has another. `wtt update && deploy` prints `diverged` in the table but exits 0, so the script goes on with an outdated main; `--json` has no `error` field.

5. `src/mainline.rs:346`: Every worktree made by `wtt new` in a repository with an ignored `.env` can no longer be landed, cleaned or removed normally. `new` silently copies the main checkout's `.env` into it, and an ignored file counts as a blocker for `remove`, `clean` and `land`. Fix: drop the copy, which neither INTENT.md nor the README mentions, or do not count a `.env` that is identical to the main checkout's as work that can be lost.

   Failure scenario: The main checkout has an ignored `.env`. After `wtt new feat` and a commit, `wtt land feat` refuses with `ignored: .env`; `land` has no --force, so the user must delete the file first. `wtt clean --yes` keeps such finished worktrees forever.

6. `src/mainline.rs:346`: `wtt new` overwrites the `.env` that belongs to the new worktree. `fs::copy` runs after the checkout and the post-checkout hook with no test for an existing file, so a tracked or hook-made `.env` is replaced by the main checkout's version, and any copy error is discarded. Fix: if the copy stays, create the file only when nothing is at the target, and report a failure.

   Failure scenario: `.env` is tracked and has a local, uncommitted secret in the main checkout. `wtt new feat` yields a worktree that already shows `.env` as modified, and `git commit -a` there commits the secret.

7. `check/mainline.py:339`: The check that tags and origin's branches survive `update` and `new` can no longer fail on a lost ref. `update_prunes_nothing` calls `held(r)` after each command but never compares the result with anything, so INTENT.md 19 is unguarded. Fix: store `held(r)` before the first command and assert with `same(held(r), before)` after `update` and after `new`.

   Failure scenario: Somebody removes `--no-prune-tags` from `FETCH`. With `fetch.pruneTags=true`, `wtt update` deletes local tags that alone hold commits, and this check still prints ok.

8. `check/effects.py:456`: The check that a restore overwrites nothing passes whatever `restore` does. In `restore_refused` the helper `refused` only returns the snapshots, the expected words and the exit code; all six calls drop that tuple, and the last `wtt restore` is not checked either, so INTENT.md 17 is unguarded there. Fix: assert in `refused` that the exit code is 1, that the words are in stderr and that `before` equals `after`, and compare the final restore with `whole` through `back`.

   Failure scenario: Somebody drops the `to.symlink_metadata()` test in `put_back`. For a file in the way, `restore` then recreates the branch and attaches HEAD before the folder move fails, so a refused restore has changed the repository, and `restore_refused` still prints ok.
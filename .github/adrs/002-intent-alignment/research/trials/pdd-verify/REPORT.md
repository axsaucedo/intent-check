# Product Model check: wtt

Report only, 2026-12-25. Neither the code nor `product-model/` was changed.

**Result: not aligned.** There are 13 gaps between the model and the code, and the README contradicts both in two places. Most of the model does match the code (see [What matches](#what-matches)).

## Scope and method

- **Requested:** the whole current product against `product-model/`, without `vendor/`.
- **Inspected:** every model file and all seven files in `src/`, read in full. The README and the relevant parts of `check/` were read as evidence, not as proof.
- **Evidence:** every gap was established by reading the source. Where a repository check also covers the behaviour, the gap says so.
- **Structural lint: not run.** Its package, `pdd-toolkit`, is not installed here and the sandbox has no network. The model's structure is therefore unchecked.

Each gap has a recommended label. These are recommendations, not decisions:

- **model-right:** keep the model, change the code.
- **code-right:** keep the code, change the model.
- **unmapped:** the code does something the model does not describe.

## Summary

| # | Gap | Label | Weight |
| --- | --- | --- | --- |
| 1 | Ignored `data` folders are treated as a cache and never named | model-right | high |
| 2 | A landing can move main and then refuse to remove the worktree | model-right | high |
| 3 | `wtt new` copies `.env` from the main checkout | unmapped | high |
| 4 | A hidden command, `wtt keep`, locks a worktree | unmapped | medium |
| 5 | `wtt update` ends as a success when main has diverged | model-right | medium |
| 6 | Leaving the screen during a failing update hides the reason | model-right | medium |
| 7 | Trash older than 14 days is deleted only by a purge | code-right | medium |
| 8 | `wtt go` does not accept a part of a name | code-right | medium |
| 9 | A purge can delete a folder that wtt did not put in the trash | model-right | low |
| 10 | Merged work that came only by cherry-pick is shown as new | code-right | low |
| 11 | Bare repositories below the chosen folders are not found | code-right | low |
| 12 | A new worktree can get a name that another worktree already has | code-right | low |
| 13 | The Keys panel does not list every key | code-right | low |

## Gaps

### 1. Ignored `data` folders are treated as a cache and never named

- **Model:** only ignored folders named `target`, `node_modules`, `.venv` or `__pycache__` are caches. Every other ignored file is named and stops a removal (`business-rules/removal-safety.md`).
- **Code:** the list has a fifth name, `data` (`src/git.rs:14`), which `is_cache` uses (`src/facts.rs:417`).
- **Effect:** `remove`, `clean --yes` and `land` move a worktree with an ignored `data/` folder to the trash without mentioning it. It can be restored until it is purged. The search for repositories also skips folders named `data` (`src/git.rs:355`), so repositories below one are missed.
- **Checks:** the check `caches` expects `data` to count as a cache, and passes. The check `walk` tests only the other four names.
- **Recommendation: model-right.** Tools can refill the other four, but `data` often holds files that exist nowhere else. Remove it from the list and change the check `caches`.

### 2. A landing can move main and then refuse to remove the worktree

- **Model:** if anything is in the way of the removal, the landing is refused and main stays as it was (`land-worktree/scenarios/refuse-a-worktree-that-cannot-land.md`). Only the commits that the landing brings into main are not in its way (`business-rules/removal-safety.md`).
- **Code:** before the merge, `to_land` ignores every blocker of kind `commits` (`src/mainline.rs:516`). That kind also covers commits that the merge will not bring in: those left behind on a detached HEAD, and those held only by private refs (`src/facts.rs:293-295`).
- **Effect:** main moves first, and then the removal is refused because of those commits. Landing again is refused too, so "landing it again only removes it" does not hold either.
- **Checks:** `left_behind` passes and confirms that such commits are named as blockers. No check that was read combines them with a landing.
- **Recommendation: model-right.** Before the merge, ignore only commits reachable from the branch that lands.

### 3. `wtt new` copies `.env` from the main checkout

- **Model:** creating a worktree makes a branch at main and a worktree on it. Copying files is not mentioned.
- **Code:** after the worktree is made, `.env` is copied from the main checkout, and a failure is ignored (`src/mainline.rs:346`). Neither the help nor the README mentions it.
- **Effect:**
  - Secrets are copied without the developer being told.
  - If git ignores `.env`, the new worktree starts with something in the way, so `remove`, `land` and `clean` refuse it.
  - If git tracks `.env`, the copy replaces the version from main with whatever is in the main checkout, including uncommitted edits.
- **Checks:** none was found.
- **Recommendation: unmapped, needs a decision.** If it is wanted, add it to the model, tell the developer, and never overwrite a tracked file. Otherwise remove it.

### 4. A hidden command, `wtt keep`, locks a worktree

- **Model:** no such capability. View help says that every command is shown.
- **Code:** `keep` is accepted (`src/main.rs:130`) and locks the worktree with the reason "kept with wtt keep" (`src/main.rs:525`). It is not in the help text (`src/main.rs:23`).
- **Effect:** the lock stops every removal, forced ones too, and landings and clean-ups. wtt has no command to undo it; its refusal points to `git worktree unlock`.
- **Checks:** none was found.
- **Recommendation: unmapped, needs a decision.** If it is wanted, add it to the model and the help, with a way to undo it. Otherwise remove it.

### 5. `wtt update` ends as a success when main has diverged

- **Model:** when main has diverged or something is in its way, the command ends as failed (`update-main/scenarios/leave-main-where-it-cannot-move.md`).
- **Code:** only `blocked` and `unreachable` count as failures (`src/mainline.rs:287`). With a diverged main the exit code is 0 and there is no `error` in the JSON.
- **Effect:** a script or agent that looks at the exit code believes main is up to date.
- **Checks:** `update_states` expects exit code 0 for a diverged main, and passes.
- **Recommendation: model-right.** A blocked main already fails, and `new` and `land` treat both cases as a stop. Count `Diverged` too and change the check.

### 6. Leaving the screen during a failing update hides the reason

- **Model:** a running change ends before the screen closes. If it fails, the screen stays and says why (`go-to-worktree/scenarios/go-to-the-selected-worktree.md`).
- **Code:** this works for every change except an update. When the update's answer lists repositories, `done` lets the screen close without looking at the error (`src/screen.rs:539-542`).
- **Effect:** after `u`, `y` and then `q` or Enter, the screen closes even if an update failed, and the reason is never seen.
- **Checks:** the check on leaving during a change covers only a removal. Screen checks cannot run in this sandbox.
- **Recommendation: model-right.** Let the screen close only when the answer has no error.

### 7. Trash older than 14 days is deleted only by a purge

- **Model:** the next removal, landing or clean-up in the same repository deletes expired trash for good, and so does a purge. This is stated in `business-rules/trash-retention.md`, `remove-worktree/scenarios/delete-what-was-kept-long-enough.md` and an edge case of `clean-up-what-is-finished.md`.
- **Code:** only `wtt trash --purge` deletes (`src/main.rs:633`). `remove`, `clean` and `land` never do. The rule refers to `src/main.rs#purge_old`, which does not exist.
- **Effect:** expired worktrees keep taking disk space until somebody purges.
- **Checks:** `purge_by_age` removes a worktree while expired ones are in the trash and expects them still to be there. It passes.
- **Recommendation: code-right.** The README describes only the purge, and never deleting as a side effect is the safer behaviour. Change the rule, remove the scenario and the edge case, and drop the dead reference.

### 8. `wtt go` does not accept a part of a name

- **Model:** the main scenario for the commands is to go by a part of the name, in any case, in REPO/NAME or the branch, with a linked worktree before a main checkout (`go-to-worktree/scenarios/go-by-a-part-of-the-name.md`).
- **Code:** only an exact name, branch or REPO/NAME matches, and a linked worktree gets no preference (`src/main.rs:439-441`).
- **Effect:** `wtt go logi` finds nothing when the worktree is called `login`.
- **Checks:** `go` expects exact matches only, and passes.
- **Recommendation: code-right.** The help text ("the one with this name or branch") and the check both describe exact matching. Rewrite the scenario. The comment at `src/screen.rs:629` still says that `go` finds what the filter finds, so it is out of date. If matching by a part is still wanted, this is model-right instead.

### 9. A purge can delete a folder that wtt did not put in the trash

- **Model:** a folder in the trash that is not the one wtt put there is never deleted (`purge-trash/scenarios/keep-what-is-in-use.md`).
- **Code:** a folder without a `.git` file is taken for the rest of an interrupted purge, even when no purge was recorded (`src/effects.rs:396`).
- **Effect:** if somebody replaced a trashed worktree with a plain folder of the same name, a purge deletes that folder. This needs manual changes inside the git folder, so it is unlikely.
- **Checks:** `purge_only_ours` passes, but it does not cover this case.
- **Recommendation: model-right.** Treat it as an interrupted purge only when the note says that a purge had begun.

### 10. Merged work that came only by cherry-pick is shown as new

- **Model:** a branch is merged when main holds all its commits and it had some of its own (`business-rules/finished-work.md`).
- **Code:** a branch counts as having its own commits only if its reflog has an entry that starts with "commit" (`src/facts.rs:352-356`). Commits that arrived only by cherry-pick or similar do not count, nor do those whose reflog entries have expired.
- **Effect:** such a branch is shown as `new` after it was merged, and a clean-up never takes it. Nothing is lost.
- **Checks:** `land_cherry_picked` passes. It covers a separate workaround for landings only.
- **Recommendation: code-right.** The code errs on the safe side. Say in the rule how a branch's own commits are recognised.

### 11. Bare repositories below the chosen folders are not found

- **Model:** every repository below the chosen folders is covered (`business-rules/repository-discovery.md`).
- **Code:** the search recognises only folders that contain a `.git` folder (`src/git.rs:349`). A bare repository such as `b.git` is found only from inside it or one of its worktrees.
- **Checks:** `bare` expects this ("only from inside"), and passes.
- **Recommendation: code-right.** State the exception in the rule.

### 12. A new worktree can get a name that another worktree already has

- **Model:** a name is refused when a branch or another worktree has it (`create-worktree/scenarios/refuse-a-name-that-cannot-be-used.md`).
- **Code:** branches, paths, and a worktree on a branch of that name without a commit are checked, but not the names of worktrees (`src/mainline.rs:369-406`).
- **Effect:** with a worktree in a folder `x` elsewhere, on a branch `y`, `wtt new x` succeeds. Both are then called `x`, and commands that take `x` refuse it as ambiguous.
- **Checks:** `new_taken` passes. Whether it covers this case was not established.
- **Recommendation: code-right.** The outcome is safe. Narrow the wording to what is checked.

### 13. The Keys panel does not list every key

- **Model:** the Keys screen shows every key and what it does (`interfaces/screen/screens/keys.md`).
- **Code:** the panel leaves out Ctrl-C, Page Up, Page Down and Space for scrolling, and the editing keys while typing (`src/screen.rs:1063`; the keys are handled at 663, 765 and 1222).
- **Recommendation: code-right.** Say that it shows the main keys.

## The README contradicts both the model and the code

In both places the model and the code agree, and the matching check passes. The model lists the README as a statement of intent, so please confirm which is meant. Recommended: correct the README.

| README | Model and code |
| --- | --- |
| Line 24: if origin does not answer, `new` stops and makes nothing | It starts from the last known main and says so (check `new_offline`) |
| Line 25: `land` runs the `pre-merge-commit` and `commit-msg` hooks | It does not run them, and names the ones it skipped (check `land_hooks`) |

## What matches

Apart from the gaps above, the source supports the model in these areas:

- **List worktrees:** what is listed, filtering, sizes, main checkouts, unread repositories, and marking what is not known.
- **Create worktree:** starting from an up to date main, refusing when main has diverged or is blocked, and the failing post-checkout hook.
- **Go to worktree:** from the screen, and refusing when not exactly one matches.
- **Diff worktree:** the place compared with, untracked and binary files, and the refusals.
- **Land worktree:** the merge, conflicts, signing, already merged work, and a program that enters after the merge.
- **Update main:** only moving forward, the 30-second limit, and never asking for a password.
- **Clean up:** showing first, the one-day rest, and looking again right before each removal.
- **Remove and restore:** all other blockers, what force may pass, resuming after an interruption, and never overwriting.
- **Trash:** browsing, and purging by age or number of days, except for gap 9.
- **Shell set-up, wrong usage and the journey** "Start work in a new worktree".
- **Other rules:** nothing is pushed, one change at a time, a yes before each change on the screen, exact references, and JSON answers.

## Checks that were run

The existing `target/release/wtt` was used; it is newer than every source file. Seventeen checks were run one by one, not the whole suite.

- **14 passed:** `caches`, `go`, `update_states`, `purge_by_age`, `bare`, `new_offline`, `land_hooks`, `land_cherry_picked`, `left_behind`, `land_program_comes`, `land_states`, `purge_only_ours`, `new_taken`, `restore_refused`.
- **3 could not finish because of the sandbox:** `blockers` and `clean` need `ps`, and `screen_update` needs a terminal. They say nothing about the product.

A passing check does not mean the model is met: `caches`, `go`, `update_states`, `purge_by_age` and `bare` pass because they expect the behaviour in gaps 1, 8, 5, 7 and 11.

## Could not be verified

- **Structural lint.** To run it where npm has network access: `node <pdd-verify-skill-dir>/scripts/run-pdd-kit.mjs --root "$PWD" lint --json`
- **The screen while running**, and the checks that need `ps`. These parts were judged from source only.
- **Gaps 2, 3, 4, 6, 9, 10, 12 and 13 were not reproduced by running wtt.** They follow from the source.

## Choices made without asking

- **No model or code change was approved or made.** In report-only mode the tool asks for no approvals, so none was given on your behalf. The labels are recommendations.
- **This file was written** although report-only mode forbids writes, because you asked for it.
- **Repository checks were run** although the tool's own rules say to read source only, because you named the command for it.
- **The check went on without the lint** after it could not be run.
- **No agents were used**, because report-only mode forbids them.

# wtt.allium against the program

Part 1 is Allium's `weed` in check mode: `wtt.allium` against all of `src/`. Part 2 is Allium's `propagate`, only as far as naming the obligations that `check/` does not cover. No code, check or specification was changed.

**How each finding was found**

- **Run**: seen by running the release build in a scratch repository.
- **Read**: seen in the code only. The screen findings are all of this kind, because the sandbox refuses terminals.

Classifications are proposals. Nobody could confirm them, and those marked **owner decides** have evidence on both sides.

**Summary**

- 20 divergences: 6 of consequence, 14 smaller ones.
- In four of the first six, a passing check demands what the code does and the specification forbids. Fixing the code there means changing the check too.
- 394 obligations: 276 covered, 26 covered in part, 5 contradicted by a check, 36 not covered, 51 that cannot be tested from outside.
- Two checks pass without asserting what their sentence says: `restore_refused` and `update_prunes_nothing`.

---

# Part 1: Divergences

## Of consequence

### 1. config.known_caches, GitReading.SettingsHideNothing: `data` counts as a cache
- **Spec:** four names: `target`, `node_modules`, `.venv`, `__pycache__` (wtt.allium:533-534). They are "folders that tools can fill again".
- **Code:** five names. `data` is the fifth (src/git.rs:14).
- **Effect (run):**
  - An ignored `data/runs.csv` is not counted and not named. A plain `remove` takes the worktree with `forced: []`, and a later purge deletes the file for good. By the same rule, `clean --yes` and `land` do not stop for it either.
  - The search for repositories skips folders named `data` (src/git.rs:355), so a repository below one is not listed.
- **Classification: code bug, owner decides.** A `data` folder is often work that no tool can fill again, and the program promises to name what is lost. Against that, the check `caches` demands five names (check/facts.py:233-248), and a code comment says that ADR-001 names them. ADR-001 is not in this repository.

### 2. RemovalEnds: a removal does not purge the old trash
- **Spec:** `PurgeTrash(worktree.repository, config.trash_retention)`: "What is old in the trash of this repository goes with the next removal" (wtt.allium:686-687).
- **Code:** `effects::remove` never purges (src/effects.rs:130-233). The only caller of a purge is `trash --purge` (src/main.rs:633-644).
- **Effect (run):** a trashed worktree aged to 30 days was still there after the next removal. The trash grows until somebody purges it.
- **Classification: spec bug.** The README says that `wtt trash --purge` does it and that "until then it still takes its disk space". The check `purge_by_age` demands that a removal leaves the old ones (check/effects.py:737-738).

### 3. UpdateEveryMain, CommandAnswers.ExitCode: `update` succeeds when main has diverged
- **Spec:** "The command fails as a whole if any of them is diverged, blocked or unreachable" (wtt.allium:908-909). `needs_attention` includes `diverged` (wtt.allium:444).
- **Code:** only `Blocked` and `Unreachable` count (src/mainline.rs:287).
- **Effect (run):** exit code 0, and no `error` in the JSON, with a diverged main. A script cannot tell this from success by the exit code.
- **Classification: code bug, owner decides.** `new` and `land` both stop at a diverged main (src/mainline.rs:42-45), and the screen sorts it with the failures (src/screen.rs:1137-1138). Against that, the checks `update_states` and `update_all` demand exit code 0 (check/mainline.py:136 and 271-272).

### 4. NewWorktreeMade: `new` copies `.env` into the new worktree
- **Spec:** silent. The rule makes a branch, a worktree and the exclude line (wtt.allium:1014-1055).
- **Code:** copies `.env` of the main checkout and ignores any failure (src/mainline.rs:346).
- **Effect (run):**
  - Secrets are copied without a word.
  - The copy then blocks the worktree: `ignored: .env`, or `untracked: .env` if nothing ignores it. In a repository with a `.env`, a worktree made by `wtt new` is refused by plain `remove` and by `land` until the copy is deleted. `clean` keeps it for the same reason.
- **Classification: code bug, owner decides.** It works against the program's own `land` and `clean`, and help, README and checks do not mention it. If it is wanted, the specification needs it, and the blockers need an answer for an unchanged copy.

### 5. No rule: the command `keep` is not specified
- **Spec:** silent. No surface provides it (wtt.allium:1611-1733).
- **Code:** `wtt keep WORKTREE` locks a worktree with the reason "kept with wtt keep" (src/main.rs:130 and 524-536). There is no command to undo it.
- **Effect (run):** it works, and the worktree is then `locked`, which even `--force` does not pass. A second `keep` fails.
- **Classification: spec gap, owner decides.** The command is also missing from `--help` (src/main.rs:23-37), from the README and from the checks. So it is either unfinished or left over.

### 6. GoToWorktree: `go` finds exact names only
- **Spec:** if no exact name matches, a part in any case does, with linked worktrees before main checkouts (wtt.allium:554-559).
- **Code:** only `named`, which is an exact name, branch or REPO/NAME (src/main.rs:407-409 and 439-442).
- **Effect (run):** `go logi` with a worktree `login` answers "no worktree matches logi".
- **Classification: spec bug.** The help says "with this name or branch", and the check `go` demands that parts find nothing (check/facts.py:1022 and 1038). The comment at src/screen.rs:629, "those that `wtt go` would find", is out of date with the code: the filter of the screen does take parts.

## Smaller

### 7. CommandAnswers.HostileNamesAreHarmless: some errors print names raw
- **Spec:** a line break or control character in a name is shown in a readable form and never obeyed by the terminal (wtt.allium:1754-1757).
- **Code:** `complain` prints its text as it is (src/main.rs:108-110), and these callers do not clean it: `--repo` with no repository there (src/main.rs:201, src/mainline.rs:325), an unknown option (src/main.rs:170), and paths in the refusals of `new` (src/mainline.rs:391-402).
- **Effect (run):** an escape sequence and a line break in the path came out raw on standard error for `list --repo`, `new --repo` and `new` in a repository with such a path. The unknown option is read only.
- **Classification: code bug.**

### 8. CommandAnswers.PlainWhenNotSeen: `diff --patch` with NO_COLOR passes escapes on
- **Spec:** a set `NO_COLOR` gets no escape sequence (wtt.allium:1750-1752).
- **Code:** without styling, the patch is printed as it is (src/main.rs:505-508). With styling, control characters are cleaned (src/main.rs:518-519).
- **Effect (run, into a pipe):** an escape in a changed file is in the output. On a terminal with `NO_COLOR` the same branch runs, so the terminal would obey it (read).
- **Classification: code bug** for a terminal. In a pipe the exact bytes are right, since the patch must apply, so the specification should say so.

### 9. ListAndRemovalAgree: reftable is not in the list
- **Spec:** the list and the removal ask the same question about blockers (wtt.allium:158-160).
- **Code:** reftable is looked at only in `effects::against` (src/effects.rs:83-85), not in `facts::blockers`.
- **Effect (run):** the list shows no blocker, and `remove` refuses each time. The refusal has a reason in words, but no `blockers`. The screen would say "nothing is in the way of removing it" (src/screen.rs:1103, read).
- **Classification: code bug.**

### 10. ListAndRemovalAgree: `list --repo` misses worktrees of other repositories inside
- **Spec:** as in 9. `nested` holds the worktrees inside this folder, of any repository (wtt.allium:297-298).
- **Code:** `list` takes the known worktrees from the repositories that it reads, and with `--repo` that is one (src/main.rs:241-243). `remove` reads all (src/main.rs:606-608).
- **Effect (run):** with a worktree of `b` inside one of `a`, `list` and `remove` name `nested`, and `list --repo a` names nothing.
- **Classification: code bug.** The removal itself is safe.

### 11. Worktree.commits_only_in_it: the commits of a squashed branch are not named
- **Spec:** all commits that go with the worktree and its branch and that no other local branch, tag or main of origin has (wtt.allium:293-296).
- **Code:** for a finished branch its own branch counts as a holder, "the work of a finished one is in main" (src/facts.rs:303-306).
- **Effect (run):** a squashed worktree has no blockers and goes with `forced: []`. After a purge and git's own clean-up its commits are gone.
- **Classification: spec bug.** Read literally, the specification would keep `clean` from ever taking a squashed one, against CleanDone (wtt.allium:845-852). The check `commit_blockers` demands what the code does. The text should make the exception.

### 12. Screen, status `leaving`: the screen can still be used and the choice can change
- **Spec:** selecting, filtering, entering and leaving need `status = open` (wtt.allium:1266, 1277, 1504, 1527).
- **Code:** while a change runs, leaving is only noted in `after`, and keys go on working (src/screen.rs:414-418 and 655-709). A later `q` replaces a chosen worktree by none, and a later Enter replaces it by another.
- **Effect (read):** Enter and then `q` during a removal ends without a path, where the specification gives the first one.
- **Classification: spec bug.** The last wish of the person seems the better behaviour, but nobody has written it down.

### 13. WorktreeScreen.AsksBeforeItChanges: Ctrl-Y counts as `y`
- **Spec:** only `y` answers the question (wtt.allium:1810-1813).
- **Code:** the key is compared without its modifiers (src/screen.rs:726-728). For the same reason Ctrl with `n`, `x`, `l`, `c`, `u`, `t` or `d` acts like the letter.
- **Effect:** read.
- **Classification: code bug.**

### 14. WorktreeCare.RefusalSaysWhy: some blockers come without advice
- **Spec:** a refusal says what to do about each kind (wtt.allium:1701-1704). In text it names up to 10 of each.
- **Code:** `next_step` has nothing for `changed`, `untracked`, `ignored`, `hidden`, `submodule`, `commits` and `operation` (src/main.rs:793-804). They get only the hint about `--force`, and that is left out for `land` and when something else blocks as well (src/main.rs:763-775).
- **Effect (run):** `land` with an untracked file names it and gives no next step.
- **Also (read):** the screen shows 20 names in its details (src/screen.rs:1099) and all of them in a refusal (src/screen.rs:1107-1113), not 10.
- **Classification: code bug** for the advice, **spec bug** for the number on the screen.

### 15. RemovalOfTrashedRefused: one whose purge was cut off is said to be restorable
- **Spec:** in `purging` it is not whole any more, and only a purge can end it (wtt.allium:747-754). `remove` says only that it is in the trash (wtt.allium:705-711).
- **Code:** `remove` answers "wtt restore ID brings it back" whenever the note says `done` (src/main.rs:575-578), and does not look at `purge`.
- **Effect (run, with the note set by hand):** `remove` advises the restore, and `restore` then refuses. If the removal had been cut off as well, `remove` gives the right answer from `put_back`.
- **Classification: code bug**, in the wording only.

### 16. WorktreeList.UnknownIsNeverEmpty: totals count an unknown size as zero
- **Spec:** what could not be found out is shown as unknown, never as zero (wtt.allium:1660-1661).
- **Code:** totals leave out unknown sizes (src/main.rs:264 and 658, src/screen.rs:848 and 1180).
- **Effect (run):** a single worktree with size `?` gives "0K on disk" in the foot.
- **Classification: code bug.**

### 17. RemovalResumed, LandingResumed: no rule when the way back is closed
- **Spec:** `remove` and `land` of one that is `halfway` need `can_go_back` (wtt.allium:699 and 1092). No rule says what happens otherwise. Only `restore` has one (wtt.allium:736-745). `land` of one in the trash has no rule either.
- **Code:** both refuse and say what is in the way (src/effects.rs:133-134, src/mainline.rs:453-455). `land` of a trashed one answers "in the trash already" (src/main.rs:575-578).
- **Classification: spec gap.** The code is sensible.

### 18. RepositorySearch.Reach: a bare repository is found only from inside
- **Spec:** every folder below the roots is searched, and a repository may be a bare git folder (wtt.allium:31 and 137-140).
- **Code:** a repository is found by a folder named `.git` (src/git.rs:349). A bare `b.git` below a root is found only when the current folder is in it or in one of its worktrees.
- **Classification: spec bug.** The check `bare` demands it: "only from inside" (check/facts.py:93).

### 19. CommandAnswers.OneDocument: `--help --json` prints the usage as text
- **Spec:** with JSON each command prints one document (wtt.allium:1742-1745).
- **Code:** help is answered before the command is read (src/main.rs:78-80).
- **Effect:** run.
- **Classification: intentional gap**, if help is not a command. One sentence in the specification would settle it.

### 20. Surfaces: what is exposed and what is answered are not the same fields
All read, except for the fields that the checks pin.
- **Agent state:** `program.pane.state` is exposed to every caller (wtt.allium:1641). The JSON leaves it out on purpose (src/facts.rs:41-43). It is in the text and on the screen.
- **Update:** `new_commits` and `needs_attention` (wtt.allium:1716-1717) are not in the JSON. The number is inside the text of `detail` (src/mainline.rs:51-57 and 253).
- **List:** `standings`, `submodules`, `operations` and the like come only as names of blockers. The other way round, the time of the last commit is in the list (`committed`, src/facts.rs:25), and the surface does not have it.
- **NO_COLOR:** "a set NO_COLOR" (wtt.allium:1751) is in the code one that is set and not empty (src/look.rs:109-112). The check `look_plain` demands that.
- **Screen:** `c` and `t` first open a panel that waits, and an empty trash opens a text panel (src/screen.rs:690-693, 701 and 1176-1179). CleanQuestionAsked and TrashShown go there at once (wtt.allium:1342-1364). `d` needs a selected row (src/screen.rs:704), and DetailsShown does not say so (wtt.allium:1377-1384).
- **Classification: intentional gap** for the agent state and the waiting panels, **spec bug** for the rest.

## The README differs from both

These are no divergences between specification and code, which agree here and are held by checks. The README is wrong.

- **`new` without origin.** README: "If origin does not answer, it stops and makes nothing." Specification (wtt.allium:1048-1050), code (src/mainline.rs:350-352) and the check `new_offline`: it starts from the last known main and says so.
- **Hooks of `land`.** README: it "runs your `pre-merge-commit` and `commit-msg` hooks". Specification (wtt.allium:1139-1140), code (src/mainline.rs:572-579) and the check `land_hooks`: they do not run, and are named.

## Process checks

- **Lifecycle of a worktree, from the code:** in place → halfway → trashed → halfway → in place; halfway or trashed → purging → purged. This is the graph of the specification. Every declared transition has a path in the code, and no undeclared one was found.
- **Update, new, land:** all declared transitions have a path in the code.
- **Screen:** all declared transitions exist. Finding 12 is about what is allowed while `leaving`.
- **Triggers:** each external trigger has an entry point. The other way round, `keep` has no trigger (finding 5).
- **Invariants:** MainCheckoutStays is enforced by the blocker `main`, which nothing passes. TrashIdsAreUnique is enforced by `new_id`. LocalBranchNamesAreUnique is git's own. TrashedIsInTrash follows from how the trash is found.
- **`allium check`:** no errors, 6 warnings or notes. Five are about external entities without a source. "MainUpdate.fetching has no exit" is not true of the program: UpdateSettles does it through a chained trigger.
- **`allium analyse`:** 5 conflicts between rules of Landing. The guards of these rules exclude each other, and the code takes one branch in each case. None is a divergence.
- **The four open questions of the specification** describe the code correctly: a purge does take a cut-off removal by its age, `clean --yes` leaves a failed one under `finished`, only the search roots can be changed, and there is Linux code for moving folders (src/effects.rs:543-545).

---

# Part 2: Obligations that the checks do not cover

`allium plan` derives 394 obligations. They were mapped to the checks by reading both. No check names an obligation, so the mapping is a judgement.

| | |
|---|---|
| Covered | 276 |
| Covered in part | 26 |
| Contradicted by a check | 5 |
| Not covered | 36 |
| Cannot be tested from outside | 51 |
| **Total** | **394** |

## Two checks that assert nothing

- **`restore_refused`** (check/effects.py:449-468). Its helper collects the state before and after and the exit code, and returns them. Nobody compares them. The check would pass if a restore overwrote the file. Run by hand, the code does refuse for an empty folder, a dangling link, a branch `w/deeper` and a branch at another commit.
- **`update_prunes_nothing`** (check/mainline.py:328-341). `held(r)` is computed and thrown away. The check would pass if every tag were pruned. Run by hand for `update`, the tag and the old branch of origin do survive.

## Contradicted by a check (5)

The check demands something else than the obligation. See the finding for which one should give way.

| Obligation | Check | Finding |
|---|---|---|
| `config-default.known_caches` | `caches` demands five names | 1 |
| `rule-success.RemovalEnds` | `purge_by_age` demands that a removal purges nothing. The rest of the rule is covered | 2 |
| `rule-success.UpdateEveryMain` | `update_states`, `update_all` demand exit code 0 when diverged | 3 |
| `surface-guarantee.CommandAnswers.ExitCode` | the same two. For other commands it is covered | 3 |
| `rule-success.GoToWorktree` | `go` demands that a part of a name finds nothing | 6 |

## Not covered (36)

**Removal, trash and restore**

| Obligation | What no check does |
|---|---|
| `derived.Worktree.is_steady`, `rule-failure.RemovalBegins.4` | Remove while HEAD and the branch disagree |
| `rule-failure.RemovalResumed.2` | Remove one that is halfway and cannot go back |
| `transition-edge.Worktree.halfway.purging` | Purge a removal that was cut off. This is also the first open question |
| `rule-failure.PurgeBegins.1` | Purge one that has another worktree inside |
| `invariant.TrashIdsAreUnique` | Have two of the same name in one trash |

**Update, new and land**

| Obligation | What no check does |
|---|---|
| `contract-invariant.GitChanging.PrunesNothing` | Assert it: see `update_prunes_nothing` above |
| `transition-edge.Landing.advancing.refused`, `rule-success.LandingNotAdvanced`, `rule-failure.LandingAdvanced.3` | Land a merged branch while main is blocked or diverged |
| `rule-failure.LandingMerges.3`, `rule-failure.LandingFindsWorkInMain.3` | Land when the fetch is blocked, by a mirror setting or by a signal |
| `rule-failure.LandingMerges.4`, `rule-failure.LandingFindsWorkInMain.4` | Have a blocker appear during the fetch, which is why it is asked twice |
| `rule-failure.LandingResumed.2` | Land one that is halfway and cannot go back |

**Diff**

| Obligation | What no check does |
|---|---|
| `rule-failure.ShowDiff.3` | Diff a worktree without a commit |

**Screen**

| Obligation | What no check does |
|---|---|
| `transition-edge.Screen.leaving.open`, `rule-success.ScreenStaysForRefusal` | Leave during a change that is then refused |
| `rule-failure.NameAsked.2`, `rule-failure.WorktreeQuestionAsked.4`, `rule-failure.UpdateQuestionAsked.2`, `rule-failure.CleanQuestionAsked.2`, `rule-failure.QuestionConfirmed.3` | Ask for a second change while one runs |
| `rule-failure.RowSelected.1`, `rule-failure.FilterTyped.1`, `rule-failure.WorktreeEntered.1`, `rule-failure.ScreenLeft.1` | Press keys while leaving. The code differs here: finding 12 |
| `rule-failure.NewQuestionAsked.2` | Press Enter on an empty name |
| `rule-failure.UpdateQuestionAsked.1`, `rule-failure.CleanQuestionAsked.1`, `rule-failure.KeysShown.1` | Type `u`, `c` or `?` as text, or over a panel |

**Defaults**

| Obligation | What no check does |
|---|---|
| `config-default.search_roots` | Run without `WTT_ROOT`. Every check sets it |
| `config-default.fetch_stop_grace` | Have a git that ignores the request to end, and see it killed after 2 seconds |
| `config-default.wait_for_other_wtt` | Hold the lock for more than 30 seconds |
| `config-default.names_shown_per_blocker` | Have more than 10 names of one kind |
| `config-default.mark_step_milliseconds` | Measure the 150 ms. Only that the mark turns is checked |

## Covered in part (26)

| Obligation | Missing |
|---|---|
| `contract-invariant.GitReading.ListAndRemovalAgree` | reftable and `list --repo`, where it does not hold: findings 9 and 10 |
| `contract-invariant.GitReading.ReadingWritesNothing` | `go`, and `trash` without `--purge` |
| `contract-invariant.GitReading.SettingsHideNothing` | `core.trustctime` and `core.checkStat`, which the code overrides |
| `contract-invariant.GitReading.CallerPointsNowhereElse` | Commands that change something. Only `list` is run with `GIT_DIR` and the like |
| `contract-invariant.GitChanging.OneAtATime` | Giving up after the wait, and a purge beside another command |
| `derived.Worktree.moved_recently`, `config-default.rest_before_clean` | The limit of one day: only "just now" and more than two days are tried. No reflog, outside of reftable |
| `rule-success.RemovalUndone`, `rule-failure.RemovalEnds.2` | lsof failing after the move. Only a program that came in is tried |
| `rule-success.RemovalOfTrashedRefused` | The state `purging`, where the advice is wrong: finding 15 |
| `rule-success.RestoreRefused`, `derived.TrashNote.can_go_back` | A branch name that clashes, and an empty folder or link at the path: see `restore_refused` above. Other reasons are covered |
| `derived.TrashNote.branch_is_taken` | `branch_held` counts worktrees on the branch, and does not assert the refusal |
| `derived.TrashNote.way_back_is_open` | A parent folder on another disk |
| `rule-success.RestoreOfPurgingRefused` | `purge_cut_off` accepts a restore if the result is whole, and never demands the refusal |
| `rule-success.FetchNotTried` | A remote without any fetch rule |
| `rule-success.FetchStopped` | That the result is `blocked`. Only the exit code and the ended programs are checked |
| `rule-failure.NewWorktreeRequested.3` | A worktree on an unborn branch of that name |
| `rule-success.WorktreeEntered` | Enter while a change runs. Only `q` and Ctrl-C are tried |
| `surface-guarantee.WorktreeList.UnknownIsNeverEmpty` | Totals, where it does not hold: finding 16 |
| `surface-guarantee.WorktreeList.AheadAndBehind` | The numbers with a diverged main. `diverged` looks at states only |
| `surface-guarantee.WorktreeCare.RefusalSaysWhy` | The limit of 10 names, and advice for each kind: finding 14 |
| `surface-guarantee.CommandAnswers.OneDocument` | `--help --json`: finding 19 |
| `surface-guarantee.CommandAnswers.PlainWhenNotSeen` | A patch with an escape in it: finding 8 |
| `surface-guarantee.CommandAnswers.HostileNamesAreHarmless` | Names in errors, where it does not hold: finding 7 |
| `surface-guarantee.WorktreeScreen.AsksBeforeItChanges` | Pasted text, a second change, and Ctrl-Y: finding 13 |

## Cannot be tested from outside (51)

The checks drive the built program. These obligations ask that a step is refused in an internal state that no command can bring about, such as settling an update twice. The order of the code rules them out. Only unit tests with a seam could try them.

- **Fetch and update:** `rule-failure.` `OriginAnswered.1`, `FetchTimesOut.1`, `FetchStopped.1`, `UpdateSettles.1`, `UpdateSettles.2`
- **New:** `rule-failure.` `NewNameStillFree.1`, `.2`, `NewNameTakenMeanwhile.1`, `.2`, `NewWorktreeMade.1`, `.2`, `NewWorktreeRefused.1`, `.2`
- **Land:** `rule-failure.` `LandingMerges.1`, `.2`, `LandingFindsWorkInMain.1`, `.2`, `LandingRefused.1`, `.2`, `LandingAdvanced.1`, `.2`, `LandingNotAdvanced.1`, `.2`, `LandingEnds.1`, `LandingKeepsWorktree.1`, `.2`
- **Removal, restore and purge:** `rule-failure.` `RemovalUndone.1`, `RemovalEnds.1`, `WorktreePutBack.1`, `PurgeEnds.1`
- **Screen:** `rule-failure.` `NamesRead.1`, `FactsRead.1`, `SizesRead.1`, `DetailsArrive.1`, `ChangeEnds.1`, `ScreenLeftAfterChange.1`, `ScreenStaysForRefusal.1`, `ScreenInterrupted.1`, `WorktreeQuestionAsked.1`
- **States:** `transition-rejected.*.status` and `transition-terminal.*.status` of `Worktree`, `OriginFetch`, `MainUpdate`, `NewRequest`, `Landing` and `Screen`

## Behaviour that neither the specification nor a check covers

- `new` copies `.env`: finding 4.
- The command `keep`: finding 5.

---

# How this was done

**Checks run.** The whole suite was not run, as asked. 14 checks were run one by one:

- **Passed (12):** `walk`, `caches`, `go`, `restore_refused`, `update_prunes_nothing`, `purge_by_age`, `update_states`, `new_offline`, `new_event`, `land_hooks`, `screen_script`, `reftable`.
- **Failed (2):** `screen_keys` and `screen_keys_all`, both with "out of pty devices". That is the sandbox and says nothing about the program.

"Covered" means that a check asserts the obligation, not that the check was seen to pass here.

**Choices made without asking.** The tool asked no question while it ran. Its instructions ask for a person in these places, and there the recommended choice was taken:

- **Classifications (`weed`).** The caller confirms or overrides them. The proposals stand as written, with "owner decides" on findings 1, 3, 4 and 5.
- **The lifecycle that was read from the code (`weed`).** It should be shown to the user for validation. It was taken as valid, since it equals the graph.
- **Uncovered obligations (`propagate`).** By default it writes the missing tests. That was left out, as the task says, and so was putting markers into the checks.

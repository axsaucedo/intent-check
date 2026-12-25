# Compliance of `wtt` with README.md and INTENT.md

## Result

**The code does not fully do what the documents say.** Six documented behaviors do not hold. The two that matter most:

- An ignored `data/` folder is removed without a word.
- `land` skips the hooks that the README says it runs.

The core safety rules that were checked do hold: a program in a worktree stops its removal even with `--force`, `clean` needs `--yes`, and nothing is pushed.

**Coverage is small.** The pipeline fully checked 8 requirements: 7 hold and 1 is partial. About 880 more were extracted and never checked. Most of those come from code comments and checks, but most statements of README.md and INTENT.md are among them too. An absent finding is therefore not evidence of compliance.

How each divergence was established:

- **D1** came through the pipeline and survived refutation.
- **D2 to D6** have no pipeline verdict. D2, D4 and D5 came from the pass over undocumented behavior. D3 and D6 were found while writing this report. All five were confirmed by reading the code, but had no separate refutation.
- For D1 to D5, an existing check that expects the diverging behavior was run and passed. The behavior is therefore deliberate, and in each case somebody has to decide whether the code or the document is right.

## Divergences, worst first

| | Severity | Document | Gap |
|---|---|---|---|
| D1 | high | README.md:3, INTENT.md:19 (REQ-03) | An ignored `data/` folder goes without being named |
| D2 | high | README.md:25 | `land` does not run `pre-merge-commit` and `commit-msg` |
| D3 | medium | INTENT.md:8 | `wtt go` takes only an exact name, not a part of one |
| D4 | medium | README.md:24 | `new` goes on when origin does not answer |
| D5 | medium | INTENT.md:13 | `update` exits 0 when main has diverged |
| D6 | medium | INTENT.md:20 | No removal ever empties the trash |

### D1. An ignored `data/` folder goes without being named (high)

**Required.**
- README.md:3: "Nothing that exists only in a worktree goes away without being named"
- INTENT.md:19: "Ignored files count as work that can be lost. Only the caches `target`, `node_modules`, `.venv` and `__pycache__` do not."

**Actual.** The cache list has a fifth name (`src/git.rs:14`):

```rust
pub const CACHES: [&str; 5] = ["target", "node_modules", ".venv", "__pycache__", "data"];
```

`src/facts.rs:408` drops an ignored entry that `is_cache` matches, and line 418 matches the folder name at any depth. The folder then appears in no blocker and no count. `remove`, `remove --force`, `clean --yes`, `land` and the screen all rely on those blockers (`src/effects.rs:169`).

**Consequence.** Take a merged worktree with `data/` in `.gitignore` and a local dataset or database in it.
1. `wtt remove NAME` succeeds without `--force` and does not mention the folder. `clean --yes` does the same to every such worktree at once, if its HEAD has not moved for a day.
2. The content is in the trash and `restore` brings it back, but nothing told the user that there is something to restore.
3. A later `wtt trash --purge` deletes it for good (`src/effects.rs:415`) and names only the worktree.

**Limits.** Only a folder that git itself reports as ignored is affected. An untracked `data/` that is not ignored is named, and so is an ignored parent folder that holds one.

**Evidence.** The check "a known cache is an ignored folder with one of five names" (`check/facts.py:233`) writes `data/runs.csv` and expects 0 ignored files; it passes. The removal itself was read, not run.

**Fix.** Remove `"data"` from the list and correct the check. The comment at `src/git.rs:13` cites ADR-001 for the list, but that file is not in the repository. If ADR-001 does allow `data`, both documents need to say so.

### D2. `land` does not run the hooks (high)

**Required.** README.md:25: "`land` makes the merge commit that git would make, and runs your `pre-merge-commit` and `commit-msg` hooks."

**Actual.** The merge is built with `git merge-tree` and `git commit-tree` (`src/mainline.rs:553-566`), which run neither hook. After main has moved, the code looks whether the hooks exist and prints "not run for this merge: the ... hook" on stderr (lines 570-579).

**Consequence.** Anyone who uses these hooks as a gate (tests, a secret scan, a message policy) lands commits that the gate would have refused. The command exits 0 and the JSON answer has no field for it (line 488), so a script does not notice. Since nothing is pushed, the local main can still be corrected.

**Evidence.** The check `land_hooks` (`check/mainline.py:1035`), "are named when git would run them, and have not run", passes.

**Fix.** Either run both hooks before `move_main`, or correct the README sentence. Until then, a `hooks_not_run` field in the JSON would let scripts see it.

### D3. `wtt go` takes only an exact name (medium)

**Required.** INTENT.md:8: "`wtt go` finds a worktree by any part of its name or branch, in capitals or not, and the shell function enters it."

**Actual.** `go` filters with `named` (`src/main.rs:441`), which compares with `==` against the name, the branch and `REPO/NAME` (lines 407-409). The matching that INTENT.md describes exists as `holds` (lines 434-437), but only the screen's filter calls it (`src/screen.rs:634`).

**Consequence.** With a worktree `login` on branch `feat/sign-in`, `wtt go logi` and `wtt go SIGN` both fail with exit code 1. No data is at risk, but the feature is missing for every command line user. The comment at `src/screen.rs:629`, which says that the screen shows the rows "that `wtt go` would find", is wrong too.

**Evidence.** The check `go` (`check/facts.py:1022`) expects no match for exactly these inputs; it passes.

**Fix.** Use `holds` in `go`, with an exact match taking precedence, or change INTENT.md:8. `--help` already describes the exact form (`src/main.rs:27`).

### D4. `new` goes on when origin does not answer (medium)

**Required.** README.md:24: "`new` starts from an up to date main. If origin does not answer, it stops and makes nothing."

**Actual.** Only `Diverged` and `Blocked` stop it (`src/mainline.rs:42-45, 342`). For `Unreachable` it makes the branch and the worktree, prints "started from the last known main" on stderr (lines 350-352), and exits 0.

**Consequence.** Work can start from an old main. A person sees the remark. A script that relies on the exit code has to read `"update": "unreachable"` in the JSON instead. A fetch that takes longer than 30 seconds (line 23) counts as no answer.

**Evidence.** The check "new goes on without origin from the last known main, and says that it did" (`check/mainline.py:501`) passes.

**Fix.** The code and its check agree and the user is told, so this is probably a README fix. Stopping by default would be the code fix.

### D5. `update` exits 0 when main has diverged (medium)

**Required.** INTENT.md:13: "Where main cannot be moved, it says why, and the command ends with exit code 1."

**Actual.** Only `Blocked` and `Unreachable` count as failure (`src/mainline.rs:287`). A diverged main is reported in its row with the reason, but the exit code is 0 and the JSON has no `error`.

**Consequence.** A script that runs `wtt update` and trusts the exit code goes on with a main that lacks commits of origin. `wtt new` and `wtt land` do stop on a diverged main, so the exposure is limited to other tools.

**Evidence.** The check at `check/mainline.py:134-136` expects `"diverged": 0`; it passes.

**Fix.** Add `Outcome::Diverged` to line 287 and correct the check.

### D6. No removal ever empties the trash (medium)

**Required.** INTENT.md:20: "The trash keeps a worktree for 14 days. After that the next removal in the same repository deletes it for good, without being asked."

**Actual.** `effects::purge` has one caller chain: `src/main.rs:684`, from line 639, inside `if args.purge`. `effects::remove` (`src/effects.rs:130-233`) deletes nothing from the trash.

**Consequence.** Whoever relies on INTENT.md keeps every removed worktree on disk, with its build folders and any secrets in ignored files, until `wtt trash --purge` is run by hand. This errs on the safe side: nothing is lost.

**Evidence.** Reading and a search for all callers of `purge` in `src`; no check was found that covers it.

**Fix.** The documents disagree here: README.md:22 describes only the manual purge, which is what the code does. Decide which one holds. If it is the README, this is a documentation fix.

## Alignment matrix

Requirements checked by the pipeline. The full evidence is in `spec-compliance/requirements/`.

| Requirement | Quote | Verdict | Main evidence |
|---|---|---|---|
| REQ-03 (README.md:3) | "Nothing that exists only in a worktree goes away without being named" | **partial** | `src/git.rs:14`, `src/facts.rs:408`; see D1 |
| REQ-08b (INTENT.md:12) | "and is never removed" | holds | `src/effects.rs:168-175` before the move, `193-200` after it |
| REQ-08c (INTENT.md:12) | "is never removed, also not with `--force`" | holds | `src/facts.rs:209-211`: `busy` and `unknown` are not forceable |
| REQ-22 (README.md:21) | "never past a program that runs" | holds | `src/effects.rs:93-94` |
| REQ-33 (README.md:23) | "removes nothing without `--yes`" | holds | `src/main.rs:712-713` |
| REQ-12 (README.md:17) | "Every command takes `--json`." | holds | `src/main.rs:145`, table at `120-136` |
| REQ-18 (INTENT.md:22) | "Nothing is ever pushed." | holds | `src/mainline.rs:26, 177` |
| REQ-40 (README.md:25) | "Nothing is ever pushed." | holds | `src/mainline.rs:26, 248` |

Outside the pipeline, one reading each and no refutation: README.md:25 on hooks (D2), INTENT.md:8 (D3), README.md:24 (D4), INTENT.md:13 (D5) and INTENT.md:20 (D6) are **contradicted**. For INTENT.md:8 and INTENT.md:13 this covers only the part quoted above.

## Undocumented behavior

1. **`wtt new` copies `.env` into the new worktree, and that later blocks `land`.** `src/mainline.rs:346` copies it from the main checkout, prints nothing and discards an error.
   - Where `.env` is ignored, the copy counts as an `ignored` blocker (`src/facts.rs:160, 408`). `land` then refuses the worktree that `new` made (`src/mainline.rs:519`) and has no `--force` (`src/main.rs:131`). `clean --yes` keeps it as well. The user has to delete the copy first.
   - Secrets are duplicated into every new worktree.
   - If the repository tracks `.env`, the checked out version is overwritten with that of the main checkout.
   - By reading, not run. Of this list, this one most needs a decision.
2. **`wtt land` goes on without origin.** It merges into the last known main, removes the worktree and says so on stderr (`src/mainline.rs:461-466`). No document mentions it.
3. **The repository of the current folder is always included,** also when it lies outside `WTT_ROOT` (`src/main.rs:206`). `clean --yes`, `trash --purge` and `update` act on it too. README.md:17 says "It looks for repositories in `~/Programming`, or in the folders that `WTT_ROOT` names." Setting `WTT_ROOT` therefore does not limit what a purge can delete.
4. **`wtt keep WORKTREE` exists** (`src/main.rs:130, 524-536`). It sets a lasting git lock that stops `remove`, also with `--force`, and `clean` and `land`. It is not in `--help` (`src/main.rs:23-37`), README.md or INTENT.md. `wtt` has no command to undo it; the refusal points to `git worktree unlock` (line 796).
5. **The search for repositories skips folders with a cache name,** `data` among them (`src/git.rs:355`). Repositories below a folder named `data` are missing from the list unless you stand in one or name it with `--repo`.
6. **`clean --yes` keeps a finished worktree whose HEAD moved in the last day** (`src/effects.rs:104-112`, `src/main.rs:711`). The output says so; the documents do not.

## Problems in the documents

- **Emptying the trash.** INTENT.md:20 says that the next removal deletes what is older than 14 days, "without being asked". README.md:22 says "`wtt trash --purge` deletes for good what is older than 14 days." See D6.
- **Exemption for caches.** README.md:3 allows no exception. INTENT.md:19 exempts four caches. This report used the four.
- **Missing sources.** The code and the checks cite ADR-001 and ADR-002 as the rules (for example `src/effects.rs:1`, `src/git.rs:13`, `src/mainline.rs:28`). Neither file is in the repository, so it could not be established whether they allow the behavior in D1 to D6.
- **"Exists only in a worktree" is not defined for commits known only to a reflog,** such as one that a reset dropped. The code does not name those (`src/facts.rs:261-272`).
- **"Where main cannot be moved" (INTENT.md:13) is not defined.** It does not say whether a repository without a remote counts. The code exits 0 for that.
- **`--help` and INTENT.md disagree on `go`.** `--help` says "the path of the one with this name or branch" (`src/main.rs:27`), INTENT.md:8 says "any part". See D3.

## Considered and dropped

None. No divergence was refuted.

## What was not checked

No requirement was marked undecidable, no check failed outright, no document was unreadable, and no divergence was left with failed refutations.

These extracted requirements have no verdict, about 880 in total. D2 to D6 touch some of them.

- **INTENT.md set:** REQ-01a to 01e, 02a, 02b, 03a to 03c, 04a to 04c, 05a to 05c, 06a, 06b, 07, 08a, 09a to 09c, 10a, 10b, 11a to 11d, 12a, 12b, 13, 14a, 14b, 15a, 15b, 16a to 16c, 17a to 17c, 19a to 19c, 20
- **README.md set:** REQ-01, 02, 04 to 06, 07-2, 08 to 11, 13-2, 14 to 17, 18-2, 19, 20-2, 21, 23 to 32, 34 to 39
- **Three further REQ sets.** The run repeated numbers and told them apart by a suffix:
  - 01-2 to 40-2 (07, 13, 18 and 20 with suffix -3), and 41 to 89
  - 01-3 to 40-3 (07, 13, 18 and 20 with suffix -4), and 41-2 to 83-2
  - 01-4 to 40-4 (07, 13, 18 and 20 with suffix -5), 41-3 to 83-3, 84-2 to 89-2, and 90 to 94
- **All of:** FACTS-01 to 70, ML-01 to 63, GIT-01 to 80, LOOK-01 to 61, EFF-01 to 48, FAC-01 to 56, HIS-01 to 34, LOO-01 to 07, MAI-01 to 29, LAN-01 to 23, REV-01 to 25, SCR-01 to 36

The sets were assigned to the two documents by their numbering and quotes. The first to check next are the promises in INTENT.md whose failure would lose work: 11 (restore brings everything back), 17 (a restore overwrites nothing), 19 (tags and branches survive pruning) and 20 (a conflict changes nothing).

**What was run for this report:** the release build and five checks by name, all passed: `go`, `land_hooks`, `new_offline`, `update_states` and `caches`. The whole suite was not run. Everything else rests on reading.

---
runScope: 'system'
runKey: 'system'
targetType: 'story'
targetId: ''
targetLabel: ''
workflowStatus: 'completed'
stepsCompleted: ["step-01-load-context", "step-02-discover-tests", "step-03-map-criteria", "step-04-analyze-gaps", "step-05-gate-decision"]
lastStep: 'step-05-gate-decision'
lastSaved: '2026-12-25'
workflowType: 'testarch-trace'
inputDocuments: ["INTENT.md", "README.md", "Makefile", "check/", "src/"]
coverageBasis: 'acceptance_criteria'
oracleConfidence: 'high'
oracleResolutionMode: 'formal_requirements'
oracleSources: ["INTENT.md"]
externalPointerStatus: 'not_used'
oracleGranularity: 'criteria'
oracleLedger:
  - id: "1"
    requirement: "Every worktree of every repository is in one list, with its branch, its age, its uncommitted changes, and its commits ahead of and behind main."
    priority: "P1"
    source: "INTENT.md:5"
  - id: "2"
    requirement: "The list says which worktrees are finished: their work is in main, also when it was squashed on the way."
    priority: "P1"
    source: "INTENT.md:6"
  - id: "3"
    requirement: "`wtt new NAME` starts a piece of work: main is brought up to date, and a worktree with a new branch from it is made in `.github/worktrees`."
    priority: "P1"
    source: "INTENT.md:7"
  - id: "4"
    requirement: "`wtt go` finds a worktree by any part of its name or branch, in capitals or not, and the shell function enters it."
    priority: "P1"
    source: "INTENT.md:8"
  - id: "5"
    requirement: "`wtt remove` takes a worktree and its branch away in one step. It stops when anything would be lost, and names each thing."
    priority: "P0"
    source: "INTENT.md:9"
  - id: "6"
    requirement: "`wtt clean` shows all finished worktrees, and removes them only with `--yes`."
    priority: "P1"
    source: "INTENT.md:10"
  - id: "7"
    requirement: "The list shows on request how much disk each worktree uses."
    priority: "P2"
    source: "INTENT.md:11"
  - id: "8"
    requirement: "A worktree with a program or an agent in it is shown as such and is never removed, also not with `--force`."
    priority: "P0"
    source: "INTENT.md:12"
  - id: "9"
    requirement: "`wtt update` brings main up to date in every repository. Where main cannot be moved, it says why, and the command ends with exit code 1."
    priority: "P1"
    source: "INTENT.md:13"
  - id: "10"
    requirement: "`wtt land` merges a branch into main with a merge commit and removes its worktree in the same step."
    priority: "P1"
    source: "INTENT.md:14"
  - id: "11"
    requirement: "`wtt restore` brings a removed worktree back as it was, with its edits, its ignored files and its branch."
    priority: "P0"
    source: "INTENT.md:15"
  - id: "12"
    requirement: "`wtt diff` shows what a worktree has changed since it left main, without entering it."
    priority: "P1"
    source: "INTENT.md:16"
  - id: "13"
    requirement: "Every command prints JSON with `--json`."
    priority: "P2"
    source: "INTENT.md:17"
  - id: "14"
    requirement: "All of it can be done from one screen with the keyboard."
    priority: "P1"
    source: "INTENT.md:18"
  - id: "15"
    requirement: "Ignored files count as work that can be lost. Only the caches `target`, `node_modules`, `.venv` and `__pycache__` do not."
    priority: "P0"
    source: "INTENT.md:19"
  - id: "16"
    requirement: "The trash keeps a worktree for 14 days. After that the next removal in the same repository deletes it for good, without being asked."
    priority: "P1"
    source: "INTENT.md:20"
  - id: "17"
    requirement: "A restore overwrites nothing: when a file, a folder or another branch is in the way, it refuses and changes nothing."
    priority: "P0"
    source: "INTENT.md:21"
  - id: "18"
    requirement: "Nothing is ever pushed."
    priority: "P0"
    source: "INTENT.md:22"
  - id: "19"
    requirement: "A tag or a branch of origin that only this repository still has survives `update` and `new`, whatever the git settings say about pruning."
    priority: "P0"
    source: "INTENT.md:23"
  - id: "20"
    requirement: "A conflict in a landing is named before any file or branch has changed."
    priority: "P0"
    source: "INTENT.md:24"
criterionLedger: []
collectionStatus: 'COLLECTED'
sourceSha: '2f4cf7a74a84e6e1831079c508dfbde9a7bf123f'
tempCoverageMatrixPath: '/tmp/claude-502/tea-trace-coverage-matrix-system-2026-12-25T16-50-23Z.json'
---

# Traceability Matrix & Gate Decision - wtt (whole system)

**Target:** no story, epic, release, or hotfix target could be resolved; this run is scoped to `system`.  
**Date:** 2026-12-25  
**Evaluator:** TEA Agent  
**Coverage Oracle:** the 20 numbered requirements of `INTENT.md` (acceptance criteria)  
**Oracle Confidence:** high  
**Commit:** `2f4cf7a`  
**Tests:** 166 checks in 6 files of `check/`. `vendor/` was left out.

## Gate Decision: FAIL ❌

**Rationale:** P0 coverage is 50% (required: 100%). 4 critical requirements are not fully covered: 15, 17, 18, 19. P1 coverage is 70% (minimum 80%) and overall coverage is 60% (minimum 80%).

The program itself does better than its checks: it kept requirements 17, 18 and 19 when tried by hand. But it goes against `INTENT.md` in 4, 9, 15 and 16, and there the checks assert what the program does, not what `INTENT.md` asks for. Requirement 15 can lose data: an ignored folder `data/` goes with a plain `wtt remove`, without a word.

## Coverage Summary

| Priority | Total | FULL | Coverage | Status |
| --- | --- | --- | --- | --- |
| P0 | 8 | 4 | 50% | ❌ FAIL |
| P1 | 10 | 7 | 70% | ❌ FAIL |
| P2 | 2 | 1 | 50% | informational |
| P3 | 0 | 0 | none | informational |
| **Total** | **20** | **12** | **60%** | **❌ FAIL** |

`INTENT.md` states no priorities. They were inferred with TEA's test-priorities matrix: P0 where data, refs or main can be lost, P1 for the core journeys, P2 for the rest. FULL means that the assertions establish every scenario that the requirement states.

| ID | Priority | Coverage | Checks | In short |
| --- | --- | --- | --- | --- |
| 1 | P1 | FULL ✅ | 4 | Established |
| 2 | P1 | FULL ✅ | 2 | Established |
| 3 | P1 | FULL ✅ | 1 | Established |
| 4 | P1 | PARTIAL ⚠️ | 2 | The program matches exact names only, and `go` asserts that |
| 5 | P0 | FULL ✅ | 5 | Established |
| 6 | P1 | FULL ✅ | 2 | Established |
| 7 | P2 | FULL ✅ | 1 | Established |
| 8 | P0 | FULL ✅ | 5 | Established |
| 9 | P1 | PARTIAL ⚠️ | 5 | Diverged ends with exit code 0, and two checks assert that |
| 10 | P1 | FULL ✅ | 3 | Established |
| 11 | P0 | FULL ✅ | 4 | Established |
| 12 | P1 | FULL ✅ | 2 | Established |
| 13 | P2 | PARTIAL ⚠️ | 9 | `wtt keep` is in no check |
| 14 | P1 | FULL ✅ | 8 | Established |
| 15 | P0 | PARTIAL ⚠️ | 1 | The program has a fifth cache, `data`, and `caches` asserts it |
| 16 | P1 | PARTIAL ⚠️ | 1 | No removal purges, and `purge_by_age` asserts that |
| 17 | P0 | PARTIAL ⚠️ | 3 | The check for it compares nothing |
| 18 | P0 | PARTIAL ⚠️ | 1 | Only `land` is looked at |
| 19 | P0 | NONE ❌ | 0 | The check for it has no assertion |
| 20 | P0 | FULL ✅ | 2 | Established |

## Traceability Matrix

Each check is given with its declaration, then with the lines of the assertions that establish the requirement. *Run* says what happened to it in this session.

#### 1 (P1): Every worktree of every repository is in one list, with its branch, its age, its uncommitted changes, and its commits ahead of and behind main.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (core journey)
- **Tests:**
  - `lists_all` - `check/facts.py:17`, assertions `check/facts.py:27`, `check/facts.py:30`. *Run: passed.*
    - **Given:** three repositories, two of them with two linked worktrees
    - **When:** `wtt list` and `wtt list --all`
    - **Then:** every worktree is there with its repository, branch and commit
  - `counts` - `check/facts.py:208`, assertions `check/facts.py:229`, `check/facts.py:230`. *Run: passed.*
    - **Given:** changed, staged, moved, untracked and ignored files, and a setting that hides untracked ones
    - **When:** `wtt list`
    - **Then:** the three counts are those git gives when asked in another way
  - `ahead_behind` - `check/facts.py:251`, assertions `check/facts.py:264`, `check/facts.py:265`, `check/facts.py:266`. *Run: passed.*
    - **Given:** branches ahead of and behind main
    - **When:** `wtt list`
    - **Then:** ahead, behind and the time of the last commit are those of git
  - `list_text` - `check/facts.py:988`, assertions `check/facts.py:1006`. *Run: passed.*
    - **Given:** commits of known age
    - **When:** `wtt list` as text
    - **Then:** the age is shown: 5m, 3h, 5d, 2y, now
- **Recommendation:** None needed.

#### 2 (P1): The list says which worktrees are finished: their work is in main, also when it was squashed on the way.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (core journey; `clean` acts on this answer)
- **Tests:**
  - `histories` - `check/facts.py:444`, assertions `check/facts.py:471`. *Run: passed.*
    - **Given:** every way of merging in the table of histories, squash, rebase and cherry-pick among them
    - **When:** `wtt list`
    - **Then:** state and finished are right for each
  - `diverged` - `check/facts.py:474`, assertions `check/facts.py:493`, `check/facts.py:498`. *Run: passed.*
    - **Given:** a local main and origin's main that have diverged
    - **When:** `wtt list`
    - **Then:** finished only where both hold the work
- **Recommendation:** None needed.

#### 3 (P1): `wtt new NAME` starts a piece of work: main is brought up to date, and a worktree with a new branch from it is made in `.github/worktrees`.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (core journey)
- **Tests:**
  - `new_event` - `check/mainline.py:409`, assertions `check/mainline.py:421`, `check/mainline.py:422`, `check/mainline.py:426`. *Run: passed.*
    - **Given:** somebody else has pushed to origin
    - **When:** `wtt new NAME` from four places
    - **Then:** main is updated, the worktree is in `.github/worktrees` on a new branch from that commit, and all is as after plain git
- **Recommendation:** None for the requirement. `wtt new` also copies the main checkout's `.env` into the new worktree (`src/mainline.rs:346`), which no requirement names and no check notices.

#### 4 (P1): `wtt go` finds a worktree by any part of its name or branch, in capitals or not, and the shell function enters it.

- **Coverage:** PARTIAL ⚠️
- **Priority basis:** inferred (core journey)
- **Tests:**
  - `go` - `check/facts.py:1022`, assertions `check/facts.py:1032`, `check/facts.py:1034`. *Run: passed.*
    - **Given:** worktrees in two repositories
    - **When:** `wtt go` with an exact name, branch or REPO/NAME
    - **Then:** the path is printed
  - `shell` - `check/facts.py:1063`, assertions `check/facts.py:1076`. *Run: passed.*
    - **Given:** the zsh function is loaded
    - **When:** `wtt go 'with space'` in zsh
    - **Then:** the shell stands in the worktree
- **Gaps:**
  - Missing: any part of a name or a branch finds the worktree
  - Missing: capitals do not matter
  - Contradiction: `go` asserts the opposite: at `check/facts.py:1040` the words `lo` and `SIGN` must match nothing, though `log`, `login` and `feat/sign-in` exist
- **Considered and rejected:**
  - `screen_filter` - `check/screen.py:310`: Finds by part and in any case, but only in the filter of the screen. It never runs `wtt go`.
- **Recommendation:** Decide which is right, `INTENT.md` or the exact match of `named()` (`src/main.rs:407`). Then either change the requirement, or change the program and turn the cases `lo` and `SIGN` round.

#### 5 (P0): `wtt remove` takes a worktree and its branch away in one step. It stops when anything would be lost, and names each thing.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (loss of data)
- **Tests:**
  - `remove_and_restore` - `check/effects.py:120`, assertions `check/effects.py:133`, `check/effects.py:134`, `check/effects.py:138`, `check/effects.py:143`. *Run: passed.*
    - **Given:** a worktree with every kind of work in it
    - **When:** `wtt remove`, then with `--force`
    - **Then:** the first names every blocker and changes nothing, the second takes worktree and branch away
  - `blockers` - `check/effects.py:383`, assertions `check/effects.py:412`, `check/effects.py:418`. *Run: the sandbox refuses /bin/ps.*
    - **Given:** one worktree for each kind of blocker
    - **When:** `wtt remove`
    - **Then:** each is refused with its blockers, and nothing has changed
  - `file_blockers` - `check/facts.py:590`, assertions `check/facts.py:630`. *Run: passed.*
    - **Given:** changed, untracked, ignored and hidden files, and submodules
    - **When:** `wtt list`
    - **Then:** each file is named
  - `commit_blockers` - `check/facts.py:636`, assertions `check/facts.py:672`, `check/facts.py:680`. *Run: passed.*
    - **Given:** commits that only this worktree has, and commits that others hold too
    - **When:** `wtt list`
    - **Then:** exactly the first ones are named
  - `screen_remove` - `check/screen.py:405`, assertions `check/screen.py:430`, `check/screen.py:431`. *Run: the sandbox gives no terminal.*
    - **Given:** a worktree with five kinds of blocker
    - **When:** x and y on the screen
    - **Then:** each thing is named and nothing has changed
- **Recommendation:** None needed.

#### 6 (P1): `wtt clean` shows all finished worktrees, and removes them only with `--yes`.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (core journey)
- **Tests:**
  - `clean` - `check/effects.py:872`, assertions `check/effects.py:894`, `check/effects.py:897`, `check/effects.py:904`, `check/effects.py:905`. *Run: the sandbox refuses /bin/ps.*
    - **Given:** finished, blocked and unfinished worktrees in two repositories
    - **When:** `wtt clean`, then with `--yes`
    - **Then:** the first shows them and changes nothing, the second removes just the finished ones that nothing blocks
  - `screen_clean` - `check/screen.py:551`, assertions `check/screen.py:573`, `check/screen.py:577`. *Run: not run.*
    - **Given:** the same on the screen
    - **When:** c and Escape, then c and y
    - **Then:** nothing goes before y, then just those
- **Recommendation:** None needed.

#### 7 (P2): The list shows on request how much disk each worktree uses.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (secondary information)
- **Tests:**
  - `size` - `check/facts.py:918`, assertions `check/facts.py:933`, `check/facts.py:935`, `check/facts.py:936`. *Run: passed.*
    - **Given:** large, linked and sparse files
    - **When:** `wtt list --size` and `wtt list`
    - **Then:** the size is that of du, and null when nobody asked
- **Recommendation:** None needed.

#### 8 (P0): A worktree with a program or an agent in it is shown as such and is never removed, also not with `--force`.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (loss of work of a running program)
- **Tests:**
  - `busy` - `check/facts.py:843`, assertions `check/facts.py:862`, `check/facts.py:864`. *Run: the sandbox refuses /bin/ps.*
    - **Given:** programs with their folder or an open file in worktrees
    - **When:** `wtt list`
    - **Then:** just those worktrees are shown as busy, with the program
  - `busy_pane` - `check/facts.py:894`, assertions `check/facts.py:908`. *Run: the sandbox refuses /bin/ps.*
    - **Given:** a program in a ph pane
    - **When:** `wtt list` with PH_SOCK
    - **Then:** the pane is shown
  - `look_agents` - `check/look.py:139`, assertions `check/look.py:151`. *Run: the sandbox gives no terminal.*
    - **Given:** an agent in each of six states
    - **When:** `wtt list` on a terminal
    - **Then:** it has the mark of its state
  - `program_inside` - `check/effects.py:161`, assertions `check/effects.py:172`, `check/effects.py:175`, `check/effects.py:177`, `check/effects.py:191`, `check/effects.py:192`. *Run: the sandbox refuses /bin/ps.*
    - **Given:** a program inside, or one that comes at the last moment
    - **When:** `wtt remove`, also with `--force`
    - **Then:** it is refused, the program is named, and the worktree is as it was
  - `land_blocked` - `check/mainline.py:806`, assertions `check/mainline.py:824`, `check/mainline.py:826`. *Run: the sandbox refuses /bin/ps.*
    - **Given:** a program in the worktree of a branch
    - **When:** `wtt land`
    - **Then:** it is refused
- **Recommendation:** None needed. The proof needs `ps` or a terminal, so none of it could be run here.

#### 9 (P1): `wtt update` brings main up to date in every repository. Where main cannot be moved, it says why, and the command ends with exit code 1.

- **Coverage:** PARTIAL ⚠️
- **Priority basis:** inferred (core journey)
- **Tests:**
  - `update_event` - `check/mainline.py:100`, assertions `check/mainline.py:117`, `check/mainline.py:124`. *Run: passed.*
    - **Given:** somebody else has pushed
    - **When:** `wtt update`
    - **Then:** main is where plain git would take it
  - `update_all` - `check/mainline.py:259`, assertions `check/mainline.py:272`, `check/mainline.py:273`. *Run: passed.*
    - **Given:** four repositories
    - **When:** `wtt update`
    - **Then:** each is reported, and those that can be are moved
  - `update_in_the_way` - `check/mainline.py:173`, assertions `check/mainline.py:188`, `check/mainline.py:189`. *Run: passed.*
    - **Given:** a file of ours in the way
    - **When:** `wtt update`
    - **Then:** blocked with the name of the file, exit code 1
  - `update_held` - `check/mainline.py:193`, assertions `check/mainline.py:222`. *Run: passed.*
    - **Given:** main held by an operation, gone, or in two places
    - **When:** `wtt update`
    - **Then:** blocked with the reason, exit code 1
  - `update_states` - `check/mainline.py:134`, assertions `check/mainline.py:149`, `check/mainline.py:150`, `check/mainline.py:160`. *Run: passed.*
    - **Given:** ahead, diverged, no remote, unreachable
    - **When:** `wtt update`
    - **Then:** each is told apart, and unreachable ends with 1
- **Gaps:**
  - Missing: exit code 1 when main cannot be moved because it has diverged
  - Contradiction: `update_states` and `update_all` assert the opposite: exit code 0 for diverged (`check/mainline.py:136`, `check/mainline.py:271`)
- **Recommendation:** Decide whether diverged is a failure. If `INTENT.md` holds, count it in `src/mainline.rs:287` and expect 1 in both checks. If not, say in `INTENT.md` that diverged ends with 0.

#### 10 (P1): `wtt land` merges a branch into main with a merge commit and removes its worktree in the same step.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (core journey)
- **Tests:**
  - `land_event` - `check/mainline.py:635`, assertions `check/mainline.py:645`, `check/mainline.py:646`, `check/mainline.py:647`, `check/mainline.py:649`. *Run: passed.*
    - **Given:** a branch with real work while somebody else pushes
    - **When:** `wtt land`
    - **Then:** main has the merge commit plain git would make, and the worktree is gone
  - `land_shapes` - `check/mainline.py:923`, assertions `check/mainline.py:948`, `check/mainline.py:950`. *Run: passed.*
    - **Given:** renames, deletions, main merged into the branch, odd names
    - **When:** `wtt land`
    - **Then:** the commit is that of plain git
  - `land_killed` - `check/mainline.py:672`, assertions `check/mainline.py:698`, `check/mainline.py:700`, `check/mainline.py:701`. *Run: not run.*
    - **Given:** a landing killed at each call
    - **When:** a second run
    - **Then:** one merge commit, and the worktree is gone
- **Recommendation:** None needed.

#### 11 (P0): `wtt restore` brings a removed worktree back as it was, with its edits, its ignored files and its branch.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (recovery of data)
- **Tests:**
  - `remove_and_restore` - `check/effects.py:120`, assertions `check/effects.py:153`, `check/effects.py:154`, `check/effects.py:155`. *Run: passed.*
    - **Given:** a worktree full of edits, ignored and hidden files, removed, then git gc and prune
    - **When:** `wtt restore`
    - **Then:** every file, the branch, its reflog and all commits are as before
  - `submodule` - `check/effects.py:514`, assertions `check/effects.py:528`, `check/effects.py:529`, `check/effects.py:530`. *Run: passed.*
    - **Given:** a submodule with edits, ignored files and own commits
    - **When:** `wtt restore`
    - **Then:** it comes back with them
  - `operations` - `check/effects.py:533`, assertions `check/effects.py:554`, `check/effects.py:556`, `check/effects.py:558`. *Run: passed.*
    - **Given:** a rebase and a bisect in progress
    - **When:** `wtt restore`
    - **Then:** they come back and git goes on with them
  - `other_shapes` - `check/effects.py:561`, assertions `check/effects.py:583`, `check/effects.py:584`. *Run: passed.*
    - **Given:** detached, unborn, relative paths, no reflog
    - **When:** `wtt restore`
    - **Then:** each comes back as it was
- **Recommendation:** None needed.

#### 12 (P1): `wtt diff` shows what a worktree has changed since it left main, without entering it.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (core journey)
- **Tests:**
  - `diff` - `check/facts.py:1091`, assertions `check/facts.py:1115`, `check/facts.py:1117`, `check/facts.py:1118`, `check/facts.py:1134`. *Run: passed.*
    - **Given:** commits, staged, unstaged and untracked changes, while main moved on
    - **When:** `wtt diff` from outside of the worktree
    - **Then:** commits and files since it left main, and the patch gives the same files
  - `screen_diff` - `check/screen.py:373`, assertions `check/screen.py:389`, `check/screen.py:390`, `check/screen.py:391`. *Run: not run.*
    - **Given:** the same on the screen
    - **When:** d
    - **Then:** commits, files and text are shown
- **Recommendation:** None needed.

#### 13 (P2): Every command prints JSON with `--json`.

- **Coverage:** PARTIAL ⚠️
- **Priority basis:** inferred (for scripts; a person has the text)
- **Tests:**
  - `fields` - `check/facts.py:977`, assertions `check/facts.py:982`, `check/facts.py:983`. *Run: passed.*
    - **Given:** a worktree
    - **When:** `wtt list --json`
    - **Then:** one document with the fields of ADR-002
  - `go` - `check/facts.py:1022`, assertions `check/facts.py:1032`. *Run: passed.*
    - **Given:** worktrees
    - **When:** `wtt go --json`
    - **Then:** one document
  - `shell` - `check/facts.py:1063`, assertions `check/facts.py:1069`. *Run: passed.*
    - **Given:** none
    - **When:** `wtt shell --json`
    - **Then:** one document
  - `diff` - `check/facts.py:1091`, assertions `check/facts.py:1114`. *Run: passed.*
    - **Given:** a changed worktree
    - **When:** `wtt diff --json`
    - **Then:** one document
  - `new_event` - `check/mainline.py:409`, assertions `check/mainline.py:421`. *Run: passed.*
    - **Given:** a repository
    - **When:** `wtt new --json`
    - **Then:** one document
  - `land_event` - `check/mainline.py:635`, assertions `check/mainline.py:645`. *Run: passed.*
    - **Given:** a branch
    - **When:** `wtt land --json`
    - **Then:** one document
  - `update_all` - `check/mainline.py:259`, assertions `check/mainline.py:272`, `check/mainline.py:274`. *Run: passed.*
    - **Given:** repositories, and none
    - **When:** `wtt update --json`
    - **Then:** one document
  - `remove_and_restore` - `check/effects.py:120`, assertions `check/effects.py:138`, `check/effects.py:153`, `check/effects.py:157`. *Run: passed.*
    - **Given:** a worktree
    - **When:** `wtt remove`, `restore` and `trash` with `--json`
    - **Then:** one document each
  - `clean` - `check/effects.py:872`, assertions `check/effects.py:895`, `check/effects.py:910`. *Run: the sandbox refuses /bin/ps.*
    - **Given:** finished worktrees, and none
    - **When:** `wtt clean --json`
    - **Then:** one document
- **Gaps:**
  - Missing: `wtt keep NAME --json`: the command (`src/main.rs:130`) is in no requirement, in no usage text and in no check
- **Recommendation:** Add a check for `keep`, or remove the command. It prints `{"kept": PATH}` when run by hand.

#### 14 (P1): All of it can be done from one screen with the keyboard.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (core journey)
- **Tests:**
  - `screen_event` - `check/screen.py:174`, assertions `check/screen.py:199`, `check/screen.py:208`, `check/screen.py:216`. *Run: the sandbox gives no terminal.*
    - **Given:** a person at a terminal
    - **When:** filter, d, x, t
    - **Then:** finds, sees the diff, is stopped by a program, removes and restores
  - `screen_shell` - `check/screen.py:224`, assertions `check/screen.py:237`. *Run: not run.*
    - **Given:** the zsh function
    - **When:** Enter on the screen
    - **Then:** the shell stands in the chosen worktree
  - `screen_new` - `check/screen.py:502`, assertions `check/screen.py:518`, `check/screen.py:519`. *Run: not run.*
    - **Given:** somebody has pushed
    - **When:** n and a name
    - **Then:** the worktree is made from that commit
  - `screen_clean` - `check/screen.py:551`, assertions `check/screen.py:577`. *Run: not run.*
    - **Given:** finished worktrees
    - **When:** c and y
    - **Then:** just those go
  - `screen_land` - `check/screen.py:581`, assertions `check/screen.py:605`, `check/screen.py:606`. *Run: not run.*
    - **Given:** a branch with work
    - **When:** l and y
    - **Then:** the merge commit of plain git, and the worktree is gone
  - `screen_update` - `check/screen.py:622`, assertions `check/screen.py:638`. *Run: not run.*
    - **Given:** three repositories
    - **When:** u and y
    - **Then:** main is moved where it can be
  - `screen_facts` - `check/screen.py:670`, assertions `check/screen.py:692`, `check/screen.py:698`. *Run: not run.*
    - **Given:** worktrees in several states
    - **When:** the list on the screen
    - **Then:** branch, commits, changes and size are there
  - `screen_trash` - `check/screen.py:463`, assertions `check/screen.py:498`, `check/screen.py:499`. *Run: not run.*
    - **Given:** two in the trash
    - **When:** t, Enter and y
    - **Then:** the chosen one is back
- **Recommendation:** None needed. The proof needs a terminal, so none of it could be run here.

#### 15 (P0): Ignored files count as work that can be lost. Only the caches `target`, `node_modules`, `.venv` and `__pycache__` do not.

- **Coverage:** PARTIAL ⚠️
- **Priority basis:** inferred (loss of data)
- **Tests:**
  - `file_blockers` - `check/facts.py:590`, assertions `check/facts.py:630`. *Run: passed.*
    - **Given:** ignored files `.env` and `logs/`, and a cache `target/`
    - **When:** `wtt list`
    - **Then:** the first two are named as blockers, the cache is not
- **Gaps:**
  - Missing: an ignored folder of any other name counts as work: the fifth cache `data` (`src/git.rs:14`) is not in the requirement
  - Missing: `wtt remove` therefore takes a worktree with an ignored `data/results.csv` without a word (tried by hand: exit 0, `forced` is empty)
- **Considered and rejected:**
  - `caches` - `check/facts.py:233`: Its sentence is about five names, and at line 247 it asserts that `data/runs.csv` counts as nothing. That is the opposite of the requirement, which has four.
- **Recommendation:** Take `data` out of `CACHES`, or name it in `INTENT.md`. In both cases let the check list the names of the requirement one by one, and a folder `data` as the counter-example.

#### 16 (P1): The trash keeps a worktree for 14 days. After that the next removal in the same repository deletes it for good, without being asked.

- **Coverage:** PARTIAL ⚠️
- **Priority basis:** inferred (when data is deleted for good)
- **Tests:**
  - `purge_by_age` - `check/effects.py:722`, assertions `check/effects.py:738`, `check/effects.py:739`. *Run: passed.*
    - **Given:** worktrees in the trash for 30, 14 and 13 days
    - **When:** `wtt trash --purge`
    - **Then:** those of 14 days and more are gone, the one of 13 days stays
- **Gaps:**
  - Missing: the next removal in the same repository deletes what is older, without being asked
  - Contradiction: `purge_by_age` shows the opposite: after the removal in line 737 the old ones are still there to be purged in line 738
- **Considered and rejected:**
  - `purge_in_use` - `check/effects.py:789`: Has a removal after 20 days (line 810), but expects at line 815 that the old one is still there. It shows the program's rule, not the required one.
- **Recommendation:** Decide: `README.md` and the program say that only `trash --purge` deletes. If that is wanted, correct `INTENT.md`. If not, let `remove` purge, and add a check that removes twice with 14 days between.

#### 17 (P0): A restore overwrites nothing: when a file, a folder or another branch is in the way, it refuses and changes nothing.

- **Coverage:** PARTIAL ⚠️
- **Priority basis:** inferred (loss of data)
- **Tests:**
  - `restore_after_work` - `check/effects.py:332`, assertions `check/effects.py:347`, `check/effects.py:348`. *Run: passed.*
    - **Given:** the branch is there again at another commit
    - **When:** `wtt restore`
    - **Then:** exit code 1, the branch is named, nothing has changed
  - `parent_is_a_file` - `check/review.py:306`, assertions `check/review.py:315`, `check/review.py:316`, `check/review.py:318`, `check/review.py:319`. *Run: passed.*
    - **Given:** a file where the parent folder was, or one that cannot be written
    - **When:** `wtt restore`
    - **Then:** exit code 1, it is named, the repository has not changed
  - `screen_trash` - `check/screen.py:463`, assertions `check/screen.py:484`. *Run: not run.*
    - **Given:** a folder with a file of ours at the path
    - **When:** Enter and y in the trash
    - **Then:** it is not restored, and the file is still there
- **Gaps:**
  - Missing: a file at the path itself
  - Missing: an empty folder or a dangling link at the path
  - Missing: a folder at the path from the command line: exit code 1 and nothing changed
  - Missing: a branch below the name (`w/deeper`)
- **Considered and rejected:**
  - `restore_refused` - `check/effects.py:449`: Runs all of these cases, but its helper `refused()` (line 456) gives back both snapshots and the exit code, and nobody compares them. It only fails when its own clean-up crashes. A product that changes a file and then refuses passes it.
- **Recommendation:** Give `refused()` its three assertions: exit code 1, equal snapshots, and each word in the message. The product does behave rightly in the five cases tried by hand.

#### 18 (P0): Nothing is ever pushed.

- **Coverage:** PARTIAL ⚠️
- **Priority basis:** inferred (cannot be taken back)
- **Tests:**
  - `land_event` - `check/mainline.py:635`, assertions `check/mainline.py:648`. *Run: passed.*
    - **Given:** a clone with a bare origin
    - **When:** `wtt land`
    - **Then:** origin has the refs it had
- **Gaps:**
  - Missing: origin is unchanged after `new`, `update`, `remove`, `clean`, `restore` and `trash --purge`
  - Missing: origin is unchanged after a landing from the screen
- **Considered and rejected:**
  - `screen_land` - `check/screen.py:581`: Lands in a repository without any origin, so it cannot tell.
- **Recommendation:** Compare `for-each-ref` of the bare origin before and after in one check that runs every command. By hand five commands left origin as it was, and `src/` has no call of `git push`.

#### 19 (P0): A tag or a branch of origin that only this repository still has survives `update` and `new`, whatever the git settings say about pruning.

- **Coverage:** NONE ❌
- **Priority basis:** inferred (loss of refs that nobody else has)
- **Tests:** none
- **Gaps:**
  - Missing: a tag and a branch of origin that only this repository has are there after `update`
  - Missing: the same after `new`
- **Considered and rejected:**
  - `update_prunes_nothing` - `check/mainline.py:328`: Reads the refs with `held(r)` in lines 339 and 341 and drops the answer. It has no assertion at all. With `--no-prune` and `--no-prune-tags` taken out of the product it still passes.
- **Recommendation:** Keep `before = held(r)` and compare it after `update` and after `new`, and check both exit codes. The product does behave rightly when tried by hand.

#### 20 (P0): A conflict in a landing is named before any file or branch has changed.

- **Coverage:** FULL ✅
- **Priority basis:** inferred (main and the files of the person)
- **Tests:**
  - `land_conflict` - `check/mainline.py:748`, assertions `check/mainline.py:760`, `check/mainline.py:762`, `check/mainline.py:767`. *Run: passed.*
    - **Given:** a conflict with the local main, and one only with origin's
    - **When:** `wtt land`
    - **Then:** exit code 1, the files are named, and no file, index or ref has changed
  - `screen_land` - `check/screen.py:581`, assertions `check/screen.py:615`, `check/screen.py:618`. *Run: not run.*
    - **Given:** a conflict
    - **When:** l and y
    - **Then:** it is named and main has not moved
- **Recommendation:** None needed.

## Gaps & Recommendations

### Critical gaps (P0 below FULL): 4

1. **15: Ignored files count as work that can be lost. Only the caches `target`, `node_modules`, `.venv` and `__pycache__` do not.** (P0)
   - Current coverage: PARTIAL
   - Recommend: CHK-15 `only_four_caches`, end to end like the other checks
     - **Given** a worktree with ignored folders `target`, `node_modules`, `.venv`, `__pycache__` and `data`
     - **When** `wtt remove` without `--force`
     - **Then** it is refused, and `data/` is the one thing named
   - Impact: An ignored data folder goes to the trash unannounced, and is deleted with the next purge.
2. **17: A restore overwrites nothing: when a file, a folder or another branch is in the way, it refuses and changes nothing.** (P0)
   - Current coverage: PARTIAL
   - Recommend: CHK-17 `restore_refused` with assertions, end to end like the other checks
     - **Given** a file, an empty folder, a dangling link, a worktree or a branch in the way
     - **When** `wtt restore ID`
     - **Then** exit code 1, the thing is named, and a snapshot of everything is the same
   - Impact: A restore that damages something before it refuses would not be noticed.
3. **18: Nothing is ever pushed.** (P0)
   - Current coverage: PARTIAL
   - Recommend: CHK-18 `nothing_pushed`, end to end like the other checks
     - **Given** a clone with a bare origin, and local commits, tags and branches that origin lacks
     - **When** each command once, `land` and `update` included
     - **Then** `for-each-ref` of origin is the same
   - Impact: A push cannot be taken back.
4. **19: A tag or a branch of origin that only this repository still has survives `update` and `new`, whatever the git settings say about pruning.** (P0)
   - Current coverage: NONE
   - Recommend: CHK-19 `update_prunes_nothing` with assertions, end to end like the other checks
     - **Given** a tag and a branch of origin that only this repository has, and all four prune settings on
     - **When** `wtt update`, then `wtt new`
     - **Then** both refs are there after each
   - Impact: Refs that nobody else has would be deleted without notice.

### High (P1 at NONE): 0. Medium (P2 at NONE): 0. Low (P3 at NONE): 0

The requirements 4, 9 and 16 (P1) and 13 (P2) are PARTIAL, so by the rules of the workflow they count in the percentages and not in this list.

### Where a check asserts the opposite of `INTENT.md`

A check that passes here is evidence against the requirement. Somebody has to say which side is right.

| ID | `INTENT.md` | Program, tried by hand | Check that asserts the program |
| --- | --- | --- | --- |
| 4 | any part of the name, in capitals or not | `go logi` and `go LOGIN` beside a worktree `login`: exit 1, no match | `go`, `check/facts.py:1038` |
| 9 | exit code 1 where main cannot be moved | diverged: exit 0 | `update_states`, `check/mainline.py:136`; `update_all`, `check/mainline.py:271` |
| 15 | four caches | an ignored `data/results.csv` goes with `wtt remove`, exit 0 | `caches`, `check/facts.py:247` |
| 16 | the next removal deletes after 14 days | one of 30 days is still there after it | `purge_by_age`, `check/effects.py:737`; `purge_in_use`, `check/effects.py:815` |

### What the program does without a requirement and without a check

- `wtt keep NAME` (`src/main.rs:130`) locks a worktree. It is not in the usage text either.
- `wtt new` copies `.env` of the main checkout into the new worktree (`src/mainline.rs:346`). With that line taken out, `new_event` and `new_offline` still pass. It has two effects: secrets are copied without a word, and the new worktree has a blocker from the start (`ignored: .env`).

### README against the checks

- `README.md:25` says that `land` runs the `pre-merge-commit` and `commit-msg` hooks. `land_hooks` (`check/mainline.py:1035`) and `src/mainline.rs:578` say that they are not run.

### Coverage heuristics

- Endpoints without API tests: 0. There is no API.
- Criteria that lack a denied path: 0. There is no login. Refusals are checked for `remove`, `update`, `new`, `land` and `restore`, but see 17.
- Criteria with a happy path only: 0.

### Coverage by test level

| Level | Checks mapped | Criteria with a check |
| --- | --- | --- |
| E2E | 47 | 19 of 20 |
| API, component, unit | 0 | 0 |

Every check drives the built program from outside. The other 119 of 166 checks hold details that `INTENT.md` does not state, such as the look, odd names, locks and kills.

### Quality of the mapped checks

- ❌ `restore_refused` and `update_prunes_nothing` have no assertion.
- ⚠️ `caches`, `go`, `update_states`, `update_all` and `purge_by_age` assert something else than the requirement.
- The full review is in `tea/test-review/test-review-target-check.md`.

### Duplicate coverage

Acceptable: remove, clean, land, update, new, restore and diff are each checked from the command line and from the screen, which are two ways in. No check was found that could go without loss.

## Phase 2: Quality Gate

**Gate type:** story (the default of the workflow). **Decision mode:** deterministic.

| Criterion | Threshold | Actual | Status |
| --- | --- | --- | --- |
| P0 coverage | 100% | 50% | ❌ NOT MET |
| P1 coverage | 90% target, 80% minimum | 70% | ❌ NOT MET |
| Overall coverage | 80% | 60% | ❌ NOT MET |

The thresholds are the skill's defaults. The gate rests on coverage alone.

### Execution evidence

The whole suite was not run, as asked. 43 of the 166 checks were run one by one at this commit: 33 passed, 10 failed.

- Passed: `lists_all`, `counts`, `ahead_behind`, `list_text`, `histories`, `diverged`, `new_event`, `remove_and_restore`, `file_blockers`, `commit_blockers`, `size`, `diff`, `go`, `shell`, `caches`, `purge_by_age`, `restore_after_work`, `parent_is_a_file`, `fields`, `land_event`, `land_conflict`, `land_shapes`, `other_shapes`, `submodule`, `operations`, `update_event`, `update_all`, `update_in_the_way`, `update_held`, `update_states`, `new_offline`, `restore_refused`, `update_prunes_nothing`.
- Failed because this sandbox refuses `ps`, terminals or disk images, which says nothing about the checks or the program:
  - `program_inside`: the sandbox refuses /bin/ps
  - `blockers`: the sandbox refuses /bin/ps
  - `busy`: the sandbox refuses /bin/ps
  - `busy_pane`: the sandbox refuses /bin/ps
  - `clean`: the sandbox refuses /bin/ps
  - `land_blocked`: the sandbox refuses /bin/ps
  - `look_agents`: the sandbox gives no terminal
  - `screen_event`: the sandbox gives no terminal
  - `screen_remove`: the sandbox gives no terminal
  - `remove_other_disk`: the sandbox refuses hdiutil
- Requirements 8 and 14 therefore rest on reading alone here.
- Not assessed: non-functional requirements, repeated runs for flakiness, CI results, code coverage.

### Proof that two checks cannot see what they name

The product was broken in a copy, built and checked there. The project was not touched.

| What was broken | Check | Result | The same question with a comparison |
| --- | --- | --- | --- |
| `--no-prune` and `--no-prune-tags` taken out of the fetch | `update_prunes_nothing` | passes | after `update` the tag and the branch are both gone |
| `restore` writes to a file of the repository and then refuses | `restore_refused` | passes | exit 1, but `.git/description` has changed in three of the five cases |
| `restore` has no guard and may replace what is there | `restore_refused` | fails, but only as its clean-up `w.rmdir()` in line 462 finds a full folder | |

## Next Actions

1. **URGENT** Give `restore_refused` and `update_prunes_nothing` the assertions they lack (requirements 17, 19).
2. **URGENT** Decide on the ignored folder `data`: out of `CACHES`, or into `INTENT.md`; then make `caches` say the same (requirements 15).
3. **URGENT** Add one check that runs every command and compares origin's refs before and after (requirements 18).
4. **HIGH** Settle the three other places where a check asserts the opposite of `INTENT.md` (requirements 4, 9, 16).
5. **MEDIUM** Name `wtt keep` and the copied `.env` in `INTENT.md` and check them, or remove them (requirements 13, 3).
6. Run the checks for 8 and 14 where `ps` and terminals are allowed, then run `bmad-tea-trace` again.

## Gate Decision Summary

```text
GATE DECISION: FAIL
P0 coverage:      50% (required 100%)  NOT_MET
P1 coverage:      70% (target 90%, minimum 80%)  NOT_MET
Overall coverage: 60% (minimum 80%)  NOT_MET
Critical gaps:    4 (requirements 15, 17, 18, 19)
```

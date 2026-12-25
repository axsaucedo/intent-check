# Spec Drift Report

Generated: 2026-12-25T16:22:01Z
Project: wtt

Compared: `specs/001-wtt/spec.md` with `src/`, in both directions. `check/`, `README.md` and `quickstart.md` were read as evidence. `vendor/` is left out.

## Summary

| Category | Count |
|----------|-------|
| Specs Analyzed | 1 |
| Requirements Checked | 92 (83 FR, 9 SC) |
| ✓ Aligned | 84 (91%) |
| ⚠️ Drifted | 8 (9%) |
| ✗ Not Implemented | 0 (0%) |
| 🆕 Unspecced Code | 4 |

The 8 drifted requirements have 5 causes: `data` counts as a cache (FR-002, FR-032), `go` takes no part of a name (FR-076, FR-092, FR-111), old trash is not purged by itself (FR-045), a diverged main exits with 0 (FR-056), and some error texts are not escaped (FR-084).

Every drift, and the two larger pieces of unspecced code, were reproduced with the built program in throwaway repositories.

## Detailed Findings

### Spec: 001-wtt - wtt, every git worktree from one program

#### Drifted ⚠️

- **FR-032**: Spec says "Ignored folders named `target`, `node_modules`, `.venv` or `__pycache__` MUST NOT block and are not named" but code treats a fifth name, `data`, the same way.
  - Location: `src/git.rs:14`, used at `src/facts.rs:417`
  - Severity: **major**. It weakens the central promise that nothing goes without being named. `data` often holds a person's own files, which a tool cannot make again.
  - Seen: with `data/` ignored and `data/only-copy.csv` in it, `list` reports `ignored: 0` and no blocker, and `remove` without `--force` succeeds with `forced: []`. The file can be restored until the trash is purged.
  - The check `caches` expects this: "one of five names".

- **FR-076**: Spec says `go` takes an exact name, "else a part of one in any case, linked worktrees before main checkouts" but code takes only the exact name, branch or `REPO/NAME`.
  - Location: `src/main.rs:441`
  - Severity: **major**. It is the point of User Story 8 (scenarios 1 and 2).
  - Seen: with worktrees `login` and `logout`, `go logi`, `go LOGIN` and `go log` all exit with 1 and "no worktree matches".
  - The check `go` expects this ("exactly this name or branch"), and the usage text says `go NAME` (`src/main.rs:27`).

- **FR-092**: Spec says "`wtt go PART`, which prints the path of the one that matches" but the command is `go NAME`. Same cause as FR-076.
  - Location: `src/main.rs:27`, `src/main.rs:439`
  - Severity: major

- **FR-045**: Spec says that after 14 days "the next `remove`, `clean --yes` or `land` in the same repository, or `trash --purge` in any, MUST delete it for good and name it" but only `trash --purge` deletes.
  - Location: `src/main.rs:604` (remove), `src/main.rs:702` (clean), `src/mainline.rs:477` (land). The only call of `purge` is at `src/main.rs:639`.
  - Severity: **moderate**. Nothing is lost, but the trash grows until somebody purges it.
  - Seen: a trashed worktree set to 30 days old was still there after `remove`, `clean --yes` and `land`.
  - Follows from it: the answers of `remove`, `land` and `clean` have no `purged` field, which Key Entities lists (spec line 394). User Story 9, scenario 2 does not hold either.
  - The check `purge_by_age` and `README.md` agree with the code.

- **FR-056**: Spec says the result `diverged` gives exit code 1 but `update` exits with 0 and no `error`.
  - Location: `src/mainline.rs:287`, which counts only `Blocked` and `Unreachable`
  - Severity: **moderate**. A script that looks at the exit code believes that main is up to date.
  - The check `update_states` expects 0.

- **FR-002**: Spec says the search skips `target`, `node_modules`, `.venv` and `__pycache__` but code also skips `data`.
  - Location: `src/git.rs:14`, used at `src/git.rs:355`
  - Severity: **moderate**. Repositories below a folder named `data` are not found, and nothing says so.
  - Seen: a repository with a linked worktree in `data/hidden` did not show up in `list`.

- **FR-084**: Spec says "Names from the disk or from git MUST be escaped in text" but some error texts print a path as it is.
  - Location: `src/main.rs:201`, `src/mainline.rs:325`, `src/mainline.rs:391`. From reading, also `src/mainline.rs:326`, `345`, `394`-`402`.
  - Severity: **minor**. It needs a path with control characters, and the lists and frames do escape.
  - Seen: in a repository folder whose name holds an escape sequence, `new` with a name whose folder is taken writes the raw escape byte to stderr.

- **FR-111**: Spec says `/` "filters by a part of `REPO/NAME` or branch, as `go` does" but `go` no longer does. The filter itself works as specified.
  - Location: `src/screen.rs:630` (its comment, `src/screen.rs:629`, still says that `go` would find the same rows)
  - Severity: minor. Goes away when FR-076 is settled.

#### Aligned ✓

**Finding repositories and worktrees**
- FR-001: roots from `WTT_ROOT` or `~/Programming` → `src/main.rs:203`
- FR-003: current repository, submodules, `--repo` → `src/git.rs:364`, `src/main.rs:200`
- FR-004: unreadable repositories are named and passed over → `src/main.rs:192`, `src/git.rs:409`
- FR-005: names → `src/git.rs:74`
- FR-006: trash not listed, foreign locks hide nothing → `src/git.rs:425`
- FR-007: branch during a rebase or bisect → `src/git.rs:392`
- FR-008: caller's git variables → `src/git.rs:226`, `src/mainline.rs:80`

**Facts**
- FR-010: fields, null for unknown → `src/facts.rs:16`, `src/facts.rs:74`
- FR-011: asking changes nothing → `src/git.rs:237`, `src/facts.rs:589`
- FR-012: file counts whatever the settings → `src/facts.rs:386`
- FR-013: which branch is main → `src/git.rs:79`
- FR-014: states → `src/facts.rs:312`
- FR-015: `squashed` → `src/facts.rs:350`, `src/git.rs:303`
- FR-016: diverged main → `src/facts.rs:324`
- FR-017: programs → `src/facts.rs:451`, `src/facts.rs:504`
- FR-018: `ph` panes → `src/facts.rs:492`, `src/facts.rs:516`

**Blockers**
- FR-025: kinds and what `--force` passes → `src/facts.rs:121`, `src/facts.rs:209`, `src/effects.rs:104`. What counts as `ignored` depends on FR-032.
- FR-026: `commits` → `src/facts.rs:287`, `src/facts.rs:263`
- FR-027: one function gives the facts → `src/facts.rs:74`, `src/effects.rs:169`
- FR-028: refusals with a way out → `src/main.rs:763`, `src/main.rs:793`

**Removing and restoring**
- FR-030: move, branch, ID → `src/effects.rs:130`, `src/effects.rs:558`
- FR-031: refusal and `--force` → `src/effects.rs:82`
- FR-033: second look for programs → `src/effects.rs:193`
- FR-034: survives git's cleaning → `src/effects.rs:489`
- FR-035: branch stays when it is held or moved → `src/effects.rs:222`
- FR-036: restores each part by itself → `src/effects.rs:254`
- FR-037: restore refuses → `src/effects.rs:262`-`312`
- FR-038: cut-off jobs can be ended → `src/effects.rs:133`, `src/main.rs:571`, `src/mainline.rs:453`
- FR-039: one wtt at a time → `src/effects.rs:440`
- FR-040: other worktrees untouched → `src/effects.rs:459`

**Trash and clean-up**
- FR-046: `--days N` → `src/effects.rs:369`
- FR-047: what a purge leaves alone → `src/effects.rs:387`, `src/effects.rs:422`
- FR-048: a begun purge → `src/effects.rs:256`, `src/effects.rs:376`
- FR-049: `clean` → `src/main.rs:702`

**Main, new work and landing**
- FR-055: `update`, forward only → `src/mainline.rs:223`, `src/mainline.rs:283`
- FR-057: when main does not move → `src/mainline.rs:245`-`267`
- FR-058: fetch → `src/mainline.rs:26`, `src/mainline.rs:104`, `src/mainline.rs:164`
- FR-059: `new` → `src/mainline.rs:320`, `src/mainline.rs:409`
- FR-060: names that `new` refuses → `src/mainline.rs:364`, `src/mainline.rs:369`
- FR-061: when `new` stops or goes on → `src/mainline.rs:342`, `src/mainline.rs:350`, `src/mainline.rs:416`
- FR-062: exclude line → `src/mainline.rs:432`
- FR-063: `land` refuses on blockers → `src/mainline.rs:510`
- FR-064: merge commit and removal → `src/mainline.rs:546`, `src/mainline.rs:477`
- FR-065: drivers, attributes, signing, hooks named and not run → `src/mainline.rs:553`-`579`
- FR-066: states that `land` refuses → `src/mainline.rs:522`
- FR-067: conflicts → `src/mainline.rs:557`
- FR-068: nothing is pushed → `src/mainline.rs:500`
- FR-069: merged but not removed → `src/mainline.rs:477`

**Naming a worktree**
- FR-075: exact names → `src/main.rs:398`, `src/main.rs:555`
- FR-077: none or several → `src/main.rs:422`
- FR-078: in the trash already → `src/main.rs:576`

**Output**
- FR-080: `--json` → `src/main.rs:84`
- FR-081: exit codes and options → `src/main.rs:138`
- FR-082: frame, pipe, `NO_COLOR` → `src/look.rs:83`, `src/look.rs:126`
- FR-083: colours → `src/look.rs:12`-`66`, `src/main.rs:304`

**CLI commands**
- FR-090 `list`, FR-091 `new`, FR-093 `diff`, FR-094 `land`, FR-095 `remove`, FR-096 `restore`, FR-097 `clean`, FR-098 `trash`, FR-099 `update`, FR-100 `shell` → `src/main.rs:120`
- FR-101: usage, and when the screen opens → `src/main.rs:71`

**The screen**
- FR-110: list → `src/screen.rs:323`
- FR-112: asks first, paste is text → `src/screen.rs:576`, `src/screen.rs:437`
- FR-113: one change at a time, leaving waits → `src/screen.rs:416`, `src/screen.rs:713`
- FR-114: own programs do not count → `src/screen.rs:40`
- FR-115: terminal given back, exit codes → `src/screen.rs:288`, `src/screen.rs:315`
- FR-116: last line and details → `src/screen.rs:840`, `src/screen.rs:926`
- FR-117: order of the columns that give way → `src/screen.rs:1017`
- FR-118: motion → `src/look.rs:22`, `src/screen.rs:166`
- FR-119: list read again, selection kept → `src/screen.rs:490`, `src/screen.rs:553`, `src/screen.rs:644`

**Success criteria**
- SC-001 to SC-009. See "How sure this is" for what a check confirmed today. SC-001 rests on the cache exception, so FR-032 bears on it: files in `data/` are recoverable, but go without being named.

#### Not Implemented ✗

None. Of FR-045 the automatic part is missing, which is counted as drift above.

### Unspecced Code 🆕

| Feature | Location | Lines | Suggested Spec |
|---------|----------|-------|----------------|
| `wtt keep WORKTREE`: a git lock with the reason "kept with wtt keep", so that no removal takes the worktree | `src/main.rs:130`, `src/main.rs:524-536` | 14 | 001-wtt |
| `new` copies `.env` from the main checkout into the new worktree | `src/mainline.rs:346` | 1 | 001-wtt |
| Keys that the table of FR-111 lacks: scrolling a panel (arrows, `j` `k`, PageUp, PageDown, Space) and editing typed text (Backspace, Ctrl-u, Ctrl-w, Ctrl-h) | `src/screen.rs:720-770`, `src/screen.rs:1219-1229` | about 20 | 001-wtt |
| The state of an agent in a `ph` pane is shown as a mark (working, blocked, done, idle, error, unknown). FR-083 mentions only "done" | `src/look.rs:55-66`, `src/main.rs:345` | 13 | 001-wtt |

**More on `keep`**: it is not in `wtt --help`, the README or the quickstart, and no check covers it. No command undoes it: the refusal points to `git worktree unlock`.

**More on `.env`** (severity: major):
- The copy blocks what the program is for. With an ignored `.env`, the usual path `new`, commit, `land` ends with "x is not landed. ignored: .env". `land` has no `--force`, so the file has to be deleted by hand first. `remove` needs `--force`, and `clean` keeps the worktree.
- If git tracks `.env`, the copy overwrites the version from main with the one in the main checkout. After an edit there, the new worktree starts as changed (` M .env`).
- If `.env` is neither tracked nor ignored, the new worktree starts with an untracked file.
- It copies secrets without a word, and a copy that fails is not reported.
- No check has a `.env` in the main checkout and then runs `new` and `land`, which is why the checks pass.

## Inter-Spec Conflicts

None: there is only one spec.

Other documents that disagree with the spec:

| Document | Says | Spec and code |
|---|---|---|
| `README.md`, "`new` starts from an up to date main" | "If origin does not answer, it stops and makes nothing" | FR-061 and the code go on from the last known main, with a remark (check `new_offline` passed) |
| `README.md`, "`land` makes the merge commit" | "runs your `pre-merge-commit` and `commit-msg` hooks" | FR-065 and the code do not run them and name them (check `land_hooks` passed) |
| `README.md`, trash | only `wtt trash --purge` deletes | the code agrees with the README, FR-045 does not |
| `quickstart.md`, "`wtt go login`" after `wtt new fix/login` | a part of the name is enough | FR-076 agrees, the code does not |

## Recommendations

None of this has been applied. For each one, the direction is a suggestion and yours to decide.

1. **Take `data` out of `CACHES`** (`src/git.rs:14`) and set the check `caches` back to four names. This changes the code, because the spec's rule protects files that cannot be made again. Settles FR-032 and FR-002.
2. **Decide about the `.env` copy.** Either remove `src/mainline.rs:346`, or specify it and make it work with `land` and `clean`, for example by not counting an unchanged copy as a blocker, and never overwriting a tracked file. As it is, it breaks `new` followed by `land`.
3. **Decide what `go` takes.** The code, its usage text and its check all say exact names, so that looks deliberate. User Story 8 and the quickstart want a part. The matching is still there for the screen (`holds`, `src/main.rs:434`). Settles FR-076, FR-092 and FR-111.
4. **Return 1 for `diverged` in `update`** (`src/mainline.rs:287`) and change the check `update_states`, so that a script notices.
5. **Change FR-045, User Story 9 and Key Entities to the code**: only `trash --purge` deletes for good. The README and the check `purge_by_age` say so already, and deleting only on request suits the program's promise.
6. **Specify `keep` or remove it.** If it stays, it needs a line in `--help`, a check, and a way back.
7. **Correct the two wrong sentences in the README**, on `new` without origin and on hooks. The hook sentence matters most: someone may rely on a `commit-msg` hook that never runs.
8. Escape the paths in the error texts of FR-084, and add the missing keys and agent marks to FR-111 and FR-083.

The checks `caches`, `go`, `update_states` and `purge_by_age` hold the drifted behaviour, so a passing suite does not show these drifts, and changing the code means changing them too.

## How sure this is

All of `src/` was read. The release build succeeded. 106 of the 166 checks were run, in groups and never the whole suite:

- **85 passed.**
- **21 could not run to their end in the sandbox.** 12 need a terminal ("out of pty devices"): `land_text`, `update_text`, `look_effects`, `new_text`, `look_meaning`, `screen_look_meaning`, `screen_look_ph`, `screen_empty`, `screen_clean`, `screen_update`, `screen_leaves_busy`, `screen_event`. 8 need `ps`: `land_blocked`, `update_hangs`, `purge_in_use`, `blockers`, `clean`, `busy`, `busy_pane`, `program_inside`. In `fsmonitor` git's daemon did not start, probably also because of the sandbox. None of them failed on an answer of wtt.
- **60 were not run**, most of them about the screen and the look.

So these rest on reading the code alone: FR-018, FR-082 and FR-083 on a terminal, FR-110 to FR-119, and SC-009. FR-017, FR-033, FR-047, FR-049 and SC-007 are confirmed only in part.

The spec is a backfill and the repository has one commit, so its history does not show whether the code or the spec changed. `ADR-001`, `ADR-002` and `FORBIDDEN.md`, which might settle it, are not in the repository.

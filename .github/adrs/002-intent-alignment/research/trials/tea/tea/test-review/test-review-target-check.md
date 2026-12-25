---
workflowType: 'testarch-test-review'
runScope: 'target'
runKey: 'target-check'
---

# Test Quality Review: check/

**Quality Score**: 0/100 (F - Critical Issues)
**Raw Deduction Score**: 0/100
**Score Cap**: 69/100
**Score Override Rule**: Highest severity CRITICAL caps effective score at 69: min(raw deduction score 0, 69) = 0.
**Review Date**: 2026-12-25
**Review Mode**: full-file
**Reviewer**: TEA Agent

---

Note: This review audits existing tests; it does not generate tests.
Coverage mapping and coverage gates are out of scope here. Use `trace` for coverage decisions.

## Executive Summary

**Overall Assessment**: Critical Issues

**Recommendation**: Block
**Verdict Rule**: Critical > 0 => Block (2 Critical).

**Context Basis**: pr_diff

**Context Waivers Applied**: 0

**Execution Mode**: subagent

### Key Strengths

✅ The checks drive the built program from outside, and most expected answers come from plain git, du or lsof, asked in another way at that moment.
✅ Refusals are mostly compared by a snapshot of every file, index and ref, and removals are killed at every step that changes something.
✅ Each check builds its own folder and an environment from nothing, so no real repository can be reached.

### Advisory Observations

ℹ️ `purge_cut_off` never cuts before `git worktree remove`. The functions in `check/effects.py:834` all read the last value of `when`. Watched while it ran: both cuts came after call 7. `lambda when=when:` sets it right.

ℹ️ `caches` (`check/facts.py:233`) wants a fifth cache, `data`. `INTENT.md` has four and counts every other ignored folder as work.

ℹ️ Four checks ignore the outcome of the command they are about, so one that crashes at once passes too: `copied_repository` (`check/review.py:128`), `branch_held` (`check/review.py:156`), `branch_in_other_case` (`check/review.py:169`) and `repository_inside` (`check/review.py:180`).

ℹ️ `screen_facts` (`check/screen.py:670`) says that the age is compared. No assertion looks at it.

ℹ️ `forms` (`check/effects.py:649`) says that `restore` takes a name, a branch, REPO/NAME or a path. It restores by id only.

ℹ️ `screen_leaves_busy` (`check/screen.py:443`) says that whatever Ctrl-C leaves can be ended. It never tries to end it.

ℹ️ `screen_motion` (`check/screen.py:859`) says 200 ms, but wants only more than 150 ms. A motion of ten seconds passes.

ℹ️ `kill_any_time` (`check/effects.py:364`) and `nothing_lost` (`check/effects.py:1030`) take another seed on each run. Both name it on failure, but the moment of the kill also depends on the speed of the machine.

ℹ️ `look_effects` (`check/effects.py:1055`) compares with `<=`, so output without a frame passes that line. In `purge_by_age` half of the expected answer in `check/effects.py:741` comes from the program.

ℹ️ The colours of the look are typed again in `check/mainline.py:392` and `check/screen.py:805`, though `look.py` names them.

### Summary

Most of these checks are strong, but two of them promise that nothing is lost and compare nothing. Both passed with a product that was broken for the purpose. Some checks also leave folders behind that would make two others fail, and only the present order of the checks hides it. The rest is mostly fixed waits, long files and small gaps. The score takes off points for each finding without regard to the number of checks, so a suite of this size reaches 0 fast. Read it as a list of work, not as a share of bad checks. All six files with checks were read in full. `lib.py`, `run.py` and `picture.py` hold no check, and were read as context.

---

## Quality Criteria Assessment

| Criterion | Status | Violations | Basis | Notes |
| --- | --- | --- | --- | --- |
| Disabled or Focused Tests | ✅ PASS | 0 | Absolute | No check is switched off |
| Hard Waits (sleep, waitForTimeout) | ❌ FAIL | 7 | Absolute | Mostly after a kill |
| Determinism (assertions always run) | ❌ FAIL | 7 | Absolute | Live clock, and assertions behind a condition |
| Isolation (cleanup, no shared state) | ❌ FAIL | 1 | Absolute | One `TMPDIR` for all checks |
| Data Factories | ✅ PASS | 0 | Applicability: the file constructs domain payloads | `repo()`, `worktree()`, `cloned()` and `full()` are used throughout |
| Explicit Assertions | ❌ FAIL | 2 | Absolute | Two checks compare nothing |
| Test Length (≤1000 lines) | ❌ FAIL | 3 | Absolute | effects.py 1070, facts.py 1163, look.py 156, mainline.py 1119, review.py 360, screen.py 950 lines |
| Test Duration (≤1.5 min) | ➖ Not measured | - | Not measured | A static read cannot time a run |
| Flakiness Patterns | ❌ FAIL | 15 | Absolute | The waits, clocks, conditions and leftovers above |

**Total Violations**: 2 Critical, 18 High, 6 Medium, 8 Low

**Convention Baseline**: unavailable: every file with checks is in the review set

---

## Quality Score Breakdown

```text
Starting Score:          100
Critical Violations:     -2 × 10 = -20
High Violations:         -18 × 5 = -90
Medium Violations:       -6 × 2 = -12
Low Violations:          -8 × 1 = -8

Bonus Points:
  Comprehensive Fixtures: +0
  Data Factories:        +0
  Network-First:         +0
  Perfect Isolation:     +0
  All Test IDs:          +0
                         --------
Total Bonus:             +0

Raw Deduction Score:     0/100
Score Cap:               69/100 (Critical)
Effective Score:         0/100
Grade:                   F
```

---

## Critical Issues (Must Fix)

### 1. `restore_refused` compares nothing

**Severity**: P0 (Critical)
**Location**: `check/effects.py:460`
**Row**: C4

**Issue**: The helper `refused()` returns both snapshots, the expected words and the exit code, and all six calls drop them. The last `restore` in line 468 is not looked at either. This was tried with a broken product in a copy: a `restore` that writes to a file of the repository and then refuses passes this check. One that really overwrites makes it fail only by accident, as the clean-up `w.rmdir()` in line 462 then crashes.

**Fix**: Compare inside of `refused()`, and check the last restore:

```python
def refused(what, *words):
    before = snapshot(p)
    out = wtt(p, "restore", id)
    same(out.returncode, 1, what)
    assert all(w in out.stderr.decode() for w in words), (what, out.stderr)
    same({k for k, v in snapshot(p).items() if before.get(k) != v}, set(), what)
```

This was tried: it passes with the real product and fails with the broken one. The last `restore` still needs its own comparison.

---

### 2. `update_prunes_nothing` has no assertion

**Severity**: P0 (Critical)
**Location**: `check/mainline.py:339`
**Row**: C4

**Issue**: `held(r)` reads the refs after `update` and after `new`, and the answer is thrown away. Nothing is read before, and both exit codes are ignored. This was tried with `--no-prune` and `--no-prune-tags` taken out of the product: `update` then deletes the tag and the branch, and the check still passes.

**Fix**: Keep the state from before and compare:

```python
want = held(r)
same(len(want.split("\n")), 3, "the fixture")
push(p, {"one": "x\n"})
answer(p, "update"), same(held(r), want, "after update")
push(p, {"two": "x\n"})
answer(p, "new", "w", cwd=r), same(held(r), want, "after new")
```

This was tried: it passes with the real product and fails with the broken one.

---

## Recommendations (Should Fix)

### 1. Killed runs leave folders in a place that other checks want empty

**Severity**: P1 (High)
**Location**: `check/effects.py:212`
**Row**: H4

**Issue**: `Cut` kills `wtt` while its temporary folder exists, and all checks share one `TMPDIR`. After `kill_restore` seven such folders were left, after `purge_cut_off` two, and `diff` (`check/facts.py:1113`) failed when it was run after either. `writes_nothing` (`check/facts.py:563`) wants the same folder empty. In a normal run both pass, but only because `effects.py` imports `facts.py`, which registers those checks first (numbers 23 and 42, the first kill is in 47). Another import or another order makes them fail.

**Fix**: Give every check that kills `wtt` a `TMPDIR` below its own `place()`, through the `env` of `Cut` and of the `Popen` calls. Let `diff` and `writes_nothing` use one of their own too, so that they see only what they made.

---

### 2. Fixed wait after a kill in `program_inside`

**Severity**: P1 (High)
**Location**: `check/effects.py:197`
**Row**: H1

**Issue**: 0.2 s are taken to be enough for the killed program to go. On a busy machine the next removal can still see it, and is refused.

**Fix**: Poll until the pid is gone, with a deadline.

---

### 3. Fixed wait for a leftover git in `kill_any_time`

**Severity**: P1 (High)
**Location**: `check/effects.py:376`
**Row**: H1

**Issue**: 0.3 s are taken to be enough for a git that the killed `wtt` had started. Nothing checks that it has ended. The random wait in line 374 is the thing tested, and is fine.

**Fix**: Start `wtt` in a process group of its own, and poll until the group is empty.

---

### 4. Fixed wait after each cut in `purge_cut_off`

**Severity**: P1 (High)
**Location**: `check/effects.py:848`
**Row**: H1

**Issue**: 0.2 s are taken to be enough before the check looks at what is left.

**Fix**: Poll until no child of the killed purge runs, with a deadline.

---

### 5. Fixed wait for the clock of the file system in `writes_nothing`

**Severity**: P1 (High)
**Location**: `check/facts.py:556`
**Row**: H1

**Issue**: 1.1 s pass only so that a later write gets another time.

**Fix**: Set the times of the files into the past with `os.utime(f, ns=...)`, and drop the wait.

---

### 6. Fixed wait after a kill in `land_program_comes`

**Severity**: P1 (High)
**Location**: `check/mainline.py:858`
**Row**: H1

**Issue**: 0.2 s are taken to be enough for the killed program to go before the second landing.

**Fix**: Poll with `alive(pid)`, which is in this file, with a deadline.

---

### 7. Fixed wait after a good poll in `land_killed_writing`

**Severity**: P1 (High)
**Location**: `check/mainline.py:1012`
**Row**: H1

**Issue**: The loop above waits for the lock and the merge as it should. Then 0.2 s are added for the rest of git's work.

**Fix**: Poll for the end of that git process instead.

---

### 8. `settled()` waits 0.4 s and checks nothing in that time

**Severity**: P1 (High)
**Location**: `check/screen.py:759`
**Row**: H1

**Issue**: Many screen checks order their steps with it. If the motion takes longer, they look too early.

**Fix**: Read until nothing has come for 0.4 s, with a deadline that fails.

---

### 9. The age in the trash is counted from the live clock

**Severity**: P1 (High)
**Location**: `check/effects.py:711`
**Row**: H2

**Issue**: `age()` moves a removal back from now, and that decides what a purge takes. The steps are whole days, so it hardly ever fails by chance. But the limit of 14 days itself is only met from one side to within a minute.

**Fix**: Let the program read the time from a variable that only checks set, and try just under and just over 14 days.

---

### 10. The rest of a day before `clean` is counted from the live clock

**Severity**: P1 (High)
**Location**: `check/effects.py:866`
**Row**: H2

**Issue**: `calm()` moves the last change of HEAD three days back. That is far from the limit of one day, so neither side of the limit is tried.

**Fix**: With a clock for checks, try just under and just over one day.

---

### 11. The same limit, written out again in `screen_clean`

**Severity**: P1 (High)
**Location**: `check/screen.py:568`
**Row**: H2

**Issue**: The reflog is moved 200,000 s back from the live clock by a copy of the code in `calm()`.

**Fix**: Call `calm()` of `effects.py`.

---

### 12. `purge_cut_off` accepts any refusal

**Severity**: P1 (High)
**Location**: `check/effects.py:852`
**Row**: H3

**Issue**: The worktree is compared only if `restore` ended with 0. If it ends in any other way, a crash included, nothing about that answer is checked.

**Fix**: Say for each step whether the restore has to work. Where it has not, want exit code 1 and the reason.

---

### 13. `odd_names` compares `[]` with `[]` if a field is missing

**Severity**: P1 (High)
**Location**: `check/facts.py:56`
**Row**: H3

**Issue**: The blockers are looked at only if the answer has them. Without the field the line cannot fail.

**Fix**: Drop the condition. `fields` (`check/facts.py:977`) says that `blockers` is always there.

---

### 14. `land_again` accepts both ends of the second landing

**Severity**: P1 (High)
**Location**: `check/mainline.py:665`
**Row**: H3

**Issue**: Exit code 0 is accepted everywhere, and an error too if it says `in the trash already`. A second run that ends the job but reports an error at the wrong step passes. The state at the end is always compared.

**Fix**: Only the cut after the last call may give the error. Pass that in for each point.

---

### 15. `screen_look_outside` passes without a frame

**Severity**: P1 (High)
**Location**: `check/screen.py:791`
**Row**: H3

**Issue**: Colours are compared only for the letters of a frame that are found. If none is drawn, nothing is compared. `look_outside` (`check/look.py:75`) counts them, this one does not.

**Fix**: Count the letters and want at least 60, as `look_outside` does.

---

### 16. `effects.py` has 1070 lines

**Severity**: P1 (High)
**Location**: `check/effects.py:1`
**Row**: H5

**Issue**: It is over the limit of 1000 lines and holds four subjects under headings of its own.

**Fix**: Move the trash and its purge (from line 700) to a file of their own.

---

### 17. `facts.py` has 1163 lines

**Severity**: P1 (High)
**Location**: `check/facts.py:1`
**Row**: H5

**Issue**: It is over the limit of 1000 lines.

**Fix**: Move go, shell and diff (from line 1019) to a file of their own.

---

### 18. `mainline.py` has 1119 lines

**Severity**: P1 (High)
**Location**: `check/mainline.py:1`
**Row**: H5

**Issue**: It is over the limit of 1000 lines, and half of it is about landing.

**Fix**: Move the landing (from line 580) to a file of its own.

---

### 19. `list_text` checks five things

**Severity**: P2 (Medium)
**Location**: `check/facts.py:989`
**Row**: M3

**Issue**: Rows with their age, escapes in names, a missing folder, `--size` and an empty list. The sentence names only the first, so a failure points the wrong way.

**Fix**: Keep rows and age here. Give the others a check and a sentence each.

---

### 20. `diff` checks three things

**Severity**: P2 (Medium)
**Location**: `check/facts.py:1092`
**Row**: M3

**Issue**: What is named, that nothing is written, and that the patch applies under odd settings. If it fails for something left in `TMPDIR`, its sentence says that commits or files are wrong.

**Fix**: Make three checks over one function that builds the repository.

---

### 21. `look_fits` checks four things

**Severity**: P2 (Medium)
**Location**: `check/look.py:116`
**Row**: M3

**Issue**: The frame at five widths, shortened names, the totals in the last line, and the columns. The sentence names the first two.

**Fix**: Move the totals and the columns to checks of their own.

---

### 22. Four blocks deep in `sequence`

**Severity**: P2 (Medium)
**Location**: `check/effects.py:982`
**Row**: M7

**Issue**: `try`, the steps, the worktrees and the kinds of change lie in each other.

**Fix**: Move the changes to one worktree (lines 982 to 990) into a method of `Model`.

---

### 23. Four blocks deep in `look_outside`

**Severity**: P2 (Medium)
**Location**: `check/look.py:71`
**Row**: M7

**Issue**: Three loops and a condition lie in each other.

**Fix**: Collect the cells of the frame in a helper, and compare that list.

---

### 24. Four blocks deep in `screen_look_outside`

**Severity**: P2 (Medium)
**Location**: `check/screen.py:791`
**Row**: M7

**Issue**: The terminal, two loops and a condition lie in each other.

**Fix**: Take the picture inside of `with`, and use the same helper as `look.py` after it.

---

### 25. What are the 9 points?

**Severity**: P3 (Low)
**Location**: `check/effects.py:269`
**Row**: L6

**Issue**: Nothing says which calls of a removal have to be among them.

**Fix**: Name the calls, as `check/mainline.py:687` does.

---

### 26. What are the 5 points?

**Severity**: P3 (Low)
**Location**: `check/effects.py:287`
**Row**: L6

**Issue**: Nothing says which calls of a restore have to be among them.

**Fix**: Name the calls in the same way.

---

### 27. 14 and 13 are the limit of the trash

**Severity**: P3 (Low)
**Location**: `check/effects.py:730`
**Row**: L6

**Issue**: They are the two sides of the 14 days, but nothing says so.

**Fix**: Use a name, such as `KEPT` and `KEPT - 1`.

---

### 28. Where does 0.3 come from?

**Severity**: P3 (Low)
**Location**: `check/look.py:74`
**Row**: L6

**Issue**: The ground is the first colour times 0.3, without a name or a source.

**Fix**: Name the ground beside `STOPS`.

---

### 29. What is 200_000?

**Severity**: P3 (Low)
**Location**: `check/screen.py:568`
**Row**: L6

**Issue**: It only has to be more than one day.

**Fix**: Use `calm()`, which has `DAY`.

---

### 30. What is (50, 34, 77)?

**Severity**: P3 (Low)
**Location**: `check/screen.py:793`
**Row**: L6

**Issue**: It is the ground of `look.py`, written out as numbers.

**Fix**: Import the named ground.

---

### 31. What is `ff5c5c`?

**Severity**: P3 (Low)
**Location**: `check/screen.py:808`
**Row**: L6

**Issue**: It is the red of an error.

**Fix**: Use `RED` of `look.py`.

---

### 32. What is `4fa3ff`?

**Severity**: P3 (Low)
**Location**: `check/screen.py:810`
**Row**: L6

**Issue**: It is the colour of a working agent.

**Fix**: Name the colours of the agent states once in `look.py`.

---

## Decision

**Recommendation**: Block

---

## Reviewed Files

- check/effects.py
- check/facts.py
- check/look.py
- check/mainline.py
- check/review.py
- check/screen.py

## Review Context

- INTENT.md
- README.md
- Makefile
- check/lib.py
- check/run.py
- check/picture.py
- src/main.rs
- src/effects.rs
- src/mainline.rs
- src/facts.rs
- src/git.rs

# Round 1 findings: what does the four jobs

**The question was whether a tool that exists beats one fresh agent with a one-page instruction. None did, on this bench.** Several equal it. All of those write far more for you to read.

The jobs: (A) infer the intent file, (B) find where project and intent diverge, (C) see whether each entry has tests, (D) see whether those tests are good.

## What was run

The bench is a copy of worktree-tool with ten planted faults. The [answer key](bench/plant.py) was committed before any tool ran. Eight faults are divergences: two features changed, two behaviours added, two false statements in the README, and two bugs that a check demands. Two are checks that compare nothing.

Everything ran as Claude sessions on Opus, in a sandbox without network. The raw output of each run is in [trials](trials). Minutes are from a busy laptop. Prices are list prices, not a bill.

| Run | Divergences, of 8 | Empty checks, of 2 | Minutes | List price | What it leaves to read |
|---|---|---|---|---|---|
| **Plain agent, intent given,** twice | 8 and 8 | 2 and 2 | 14 and 10 | $3.50 and $3.34 | one report |
| **Plain agent, from the intent it inferred itself** | 8 | 2 | 3 + 30 | $6.38 | one page and one report |
| allium | 8 | 2 | 10 + 9 | $8.55 | a specification of 1,869 lines, and a report |
| linked-intent | 8 | 2 | 29 + 30 | $14.17 | 27 files, 2,033 lines, and a report |
| pr-test-analyzer, asked to look at the whole program | 8 | 2 | 18 | $3.82 | one report |
| Claude Code's own review, given the diff | 7 | 2 | 19 | $2.92 | 9 findings |
| Trail of Bits, 8 requirements | 8 | not its job | 17 | $11.22 | one report, and 8 files |
| BMAD test architect | 7 | 2 | 16 | $12.87 | 4 files, 1,574 lines |
| pdd-kit | 8 | 0 | 10 + 7 | $7.43 | 78 files, and a report |
| spec-kit-sync | 8 | 0 | 6 + 24 | $5.94 | 4 files, 613 lines, and a report |
| spec-drift, no model | 0 | 0 | under 1 | none | nothing found |
| cargo-mutants, no model | not its job | 0 | 44 | none | 17 survivors, for a small part of the code |

I kept the score, and I also wrote the baseline and the faults. **A difference of one or two in this table means nothing, and the ten faults were too easy to rank the good runs.**

- pdd-kit does not claim job D, so its zero there is no failure. spec-kit-sync does not either.
- Trail of Bits found 887 requirements, most of them in the code and its checks, and examined 8. Only one of its eight divergences went through its own refuters; the others came from its look at undocumented behaviour and from writing the report. Its earlier run was cut off by a default limit after ten minutes and cost another $8.06.
- The first run of Claude Code's review could not read the diff, because of my sandbox. It found 7 of 10 then. The table has the second run.
- linked-intent was run as its map and its audit. Its experiment in which one agent rebuilds the code from the specification was not run.
- cargo-mutants needed a small Rust test that wraps the Python checks.
- Codex and Copilot did not run, since no code may go to OpenAI or GitHub.

## What held

**A. An agent can infer the intent.** On worktree-tool both runs cover all 14 features that were written down before it was built. On knowledge-base, a second project, one run covers 13 of 14 and half of the last one: it has the editor and leaves out reading a page in `ph view`. I read all 25 entries and followed several of their sources, and saw no false entry. That is my reading and not a proof. It took 2 to 6 minutes. allium was run on the same project and wrote 2,382 lines; by a search for each feature it covers the same 13, and I did not read it all.

**The list of disagreements is as useful as the list of promises.** Each run ended with places where documents, code and checks disagree, and with questions for the owner.

**B. An agent finds the divergences,** also from a page that it inferred itself.

**C and D. Its verdicts on tests hold.** Reading alone can be wrong, so a separate agent, which saw no verdict, broke 14 of the promises in two ways each. The checks noticed 25 of the 28 breaks.

| What both checking runs had said about the tests of an entry | Entries | Breaks | Noticed |
|---|---|---|---|
| "yes, they would notice" | 7 | 14 | 14 |
| "partly", or the two runs differed | 6 | 12 | 11 |
| "no" | 1 | 2 | 0 |

- No "yes" was wrong, and neither was the one "no". The missed break under "partly" was in another place than the two runs had named.
- One of the 25 was noticed only outside the sandbox, where a check can call `ps`. One more was noticed by luck: an empty check stumbled over the damage in its next step.
- The plan was to do this on phactory. Its tests need real terminals, which the sandbox refuses, so it was done on worktree-tool.

**Two runs mostly agree.** On 20 phactory features they gave the same verdict on 16, and the other four were "yes" against "partly". Both found that 14 of the 15 tests marked `ref: tmux` never ask tmux.

**The whole pass is affordable.** Infer and check took 13 to 44 minutes and $6 to $7 at list price.

## What the bigger tools add

They find more beyond the ten. Two extras were tried by hand on the unchanged worktree-tool, and [both are real bugs](trials/extra/output.txt) that its 166 checks miss:

- `wtt land` merges into main and then refuses to remove the worktree, when a commit was left behind on a detached HEAD. Only pdd-kit saw it.
- An error of `wtt new` prints control characters from a folder name raw. allium, linked-intent, spec-kit-sync and one run of the plain agent saw it.

Three ideas are worth taking, and none needs the tool:

1. **Say which side is wrong:** the code, the intent, or nobody has decided (pdd-kit, allium).
2. **Look at what the program does that no entry names.** Most of them do this, and so did the baseline.
3. **Break it to prove it.** This is not from a tool. It is what showed that the verdicts hold.

## What did not hold

- **Fixed code alone found none of the ten.** spec-drift looks for names from documents in Rust code. cargo-mutants cannot make the fault that one empty check lets through, since it does not remove an argument from a call.
- **Scores and gates added nothing.** BMAD gave the checks 0 of 100 and "block". The checks had noticed 25 of 28 breaks.

## The same two steps on the real project

The last run was on worktree-tool as it is, without planted faults, from the page that the plain agent had inferred. It took 41 minutes and $4.22, and [its report](trials/clean-check/REPORT.md) names 28 problems. I tried five of them by hand, the first among them, and [all five are real](trials/extra/clean-check.txt):

- **Ctrl-C during `wtt land` leaves main half written.** In my try 243 files lay in the main checkout, main had not moved, and landing again was refused because of them.
- A commit that `git reset` dropped is not named by `wtt remove`, and is gone after a purge and git's own clean-up.
- The merge message leaves out "into trunk", which git writes when main has that name.
- Landing skips the hook `prepare-commit-msg` without saying so.
- `wtt go sho` picks a worktree although the main checkout fits as well.

Nobody has tried the other 23. **28 is too many to read.** About a third are small things or matters of taste, and they stand in the same list as the first one. It also missed the landing bug above that pdd-kit found, so one run does not find everything.

## What this does not show

- One project with faults, and one more for inference. Both were built by agents, with good documents and many checks. An old project with poor documents is not tried.
- One vendor's model. An agent judges agents' work here, and the breaking is the only part that does not rest on an opinion.
- Nobody has tried what happens over months: whether the page stays true, and whether you go on reading the reports.
- Whether two runs of the breaking agree. It ran once.

**No second round is needed to decide.** What is open is about use over time, and only use can answer it.

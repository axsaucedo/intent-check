# What it could be: alignment with intent

## In five sentences

An agent reads a project and writes one page: what a user can rely on. You correct that page, and from then on it is the truth. Another agent, which did not build the project, compares the project with the page. It tells you which promises do not hold, what the program does that nobody asked for, and which tests would not notice a broken promise. There is no program to maintain, only two pages of instructions for agents.

## The steps on a project

| Step | Who | Time in the trials |
|---|---|---|
| 1. Infer: write `INTENT.md`, with a source for each entry, a list of what disagrees, and questions for you | agent | 2 to 6 minutes |
| 2. Correct the page and answer the questions | you | not measured |
| 3. Check: compare the project and its tests with the page, and write a report | a fresh agent | 10 to 41 minutes |
| 4. Say for each problem what is wrong: the code or the page | you | not measured |
| 5. If you want proof for the tests: break features in a copy and see whether the tests notice | another fresh agent | most of an hour for 14 entries |

## An example with real output

The project is worktree-tool as it is today, with 166 checks that pass. Step 2 was skipped, so the page is as the agent inferred it. The lines are shortened.

**The page.** One of its 25 entries:

> 6. **An interruption loses nothing.** If a removal, a restore or a landing is killed at any moment, the work is still in its place or restorable, and running the same command again finishes it. [...]

**The report.** The first of its problems, and the row for that entry:

> 1. **Ctrl-C while a landing writes the files of main leaves them half written, and no later run finishes it.** [...] Against entry 6 (`INTENT.md:19`); code `src/mainline.rs:266`. The kill checks end only wtt and let its git finish (`check/mainline.py:683`). Certain, run.

| Entry | Holds | Would the checks notice |
|---|---|---|
| 6 Interruption loses nothing | not (1) | partly: git itself is never stopped |

**Is it true?** I tried it by hand, in a sandbox:

```
files in main: 243, main: one, status lines: 243
wtt: big/w is not landed: main is blocked: The following untracked working tree files would be overwritten by merge: ...
```

So a real bug, in a finished project, together with the reason why its tests miss it. The [whole report](research/trials/clean-check/REPORT.md) has 28 problems. I tried five, and all five are real. 28 is too many to read, so the real thing would put ten at most on top.

## What is an agent and what is fixed code

| Part | What | Why |
|---|---|---|
| Inferring the page, comparing, judging tests | agent | It needs reading and judgement. Fixed code alone found none of ten planted faults, and an agent found all ten. |
| Running the program and its tests | the project's own commands | What happened when it ran is evidence and not an opinion. |
| Keeping the page and its history | git | It is there already. |
| Anything else | nothing | No parser, no database, no scores. |

## What it costs

Infer and check together: 13 to 44 minutes and $6 to $7 at list price, on a busy laptop. It runs on your plan, so that is a measure of use and not a bill.

## What it cannot do

- **It does not find everything.** The run above missed a landing bug that another tool found.
- **Two runs differ a little.** On 20 features they gave the same verdict on 16. The rest were "yes" against "partly".
- **It cannot know what you want.** An inferred page describes what the project does today, mistakes included, until you correct it.
- **It is an agent judging agents.** Only running and breaking the program get around that.
- **It is not tried** on an old project with poor documents, or over months.

## Three shapes

1. **Smallest: two prompts.** Two files that you give to an agent by hand. This is what the trials measured.
2. **Recommended: two skills.** The same two pages as `/intent-infer` and `/intent-check` in one small plugin for Claude Code. The report has ten problems at most on top, each marked with the side that is wrong. Breaking features is an option of the check. The new wording is run on the bench again before you get it.
3. **Ambitious: the loop.** The check runs after each merge or each night. What you mark as wrong becomes work for an agent, and a fresh check confirms the fix. This is the reconciliation loop of your software factory. None of it is tried, and I would only start it after some weeks with the second shape.

## With ph

As a ph plugin it would be thin: a command that opens a pane, starts a fresh agent there with the check, and shows the report when it is done. The skills work without ph, so nothing has to wait for ph's plugins.

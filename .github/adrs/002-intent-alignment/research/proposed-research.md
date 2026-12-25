# Research: alignment with intent

The question: can agents, with a small fixed part under them, tell a person whether a project does what it is meant to do, and whether its tests would notice if it stopped? What is the smallest thing worth having?

The owner approved this round on 2026-12-25, so it runs without waiting. It ends with proposed decisions and one page, not with a build.

## What exists already

- The first tool in this repository answers with fixed code: a table parser, a search for a marker, counted words. Its owner calls it hardcoded. It found one thing worth keeping: 21 of 22 tests of phactory that claim tmux never ask tmux. A person or a model reading the tests would have found that too.
- The software factories wiki has pages on holdouts, gamed checks, mutation testing and independent review. They are input here and are not repeated.
- The fault planter plants small faults by rule and counts what a project's checks catch. It does not know which intent a fault breaks.

## Desk research

For each: what it takes as the truth, how it finds divergence, what a person has to maintain, and why people drop it.

1. Spec-driven development with agents, and anything that infers a specification from code.
2. Requirements traceability, specification by example, test quality, and what is measured about models that judge tests.

## Spikes

| # | Question | How | What would say no |
|---|---|---|---|
| 1 | How much of the intent can an agent infer from a project, and what does it invent? | An agent sees a copy of worktree-tool and one of knowledge-base without the design record and reports. A second agent compares its file with the version 1 list written before the build. | It misses a third of the list, or a tenth of its entries are false. |
| 2 | Is an agent right when it says that a test would catch the feature breaking? | Ten intents of phactory, drawn at random. A judge reads the tests and gives a verdict with file and line. Another worker, who does not see the verdicts, breaks each feature in a copy and runs the tests. | It is wrong on more than two of ten. |
| 3 | How much do two judges agree? | The judging of spike 2, twice, with fresh agents and the same brief. | They differ on more than two of ten. |
| 4 | Does an agent find divergence between an intent file and a project? | Known divergences are planted in a copy. A fresh agent looks for them and is not told how many there are. | It misses a third, or most of what it reports is noise. |
| 5 | What does one whole pass cost, and does it read as one thing? | One agent goes through all steps on a real project from a one-page instruction. | More than an hour, or a report nobody would read. |

Tokens and minutes are taken from what the harness reports for each worker.

## Limits known before the start

- One model judges, builds and compares. Agreement between two runs of it is not independence.
- Ten intents and two projects are samples. They can show that something fails, and not how often it works.
- Both projects of spike 1 were built by agents that wrote long READMEs. A project of a person may say less.

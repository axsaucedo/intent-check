# Proposed research: alignment with intent

**Status: proposed on 2026-12-25. Nothing here starts before you approve or change it.**

## The question

Can an agent, with a small fixed part under it, tell you whether a project does what you want, and whether its tests would notice if it stopped? And what is the smallest version worth having?

You described the steps: write the expected behaviour down in one file, inferred from the project and corrected by you; find where the project diverges from it; see whether each entry has tests; see whether those tests are good. The research is to find out which of these an agent does well enough to trust, before we decide anything.

## What exists already

- **The tool in this repository** does it with fixed code, and you found that hardcoded. It gave one result worth keeping: 21 of 22 tests of phactory that claim tmux never ask tmux. It is not a base for this work.
- **Allium** is the closest thing we know. Its commands turn code into a specification, find where the two diverge, and make tests from it. It has its own language, and we know of nothing in it that judges whether tests are good. We have read its README and never tried it.
- **Kiro, Spec Kit, Tessl and OpenSpec** write a specification before the code. Whether they notice when code and specification drift apart is a question for the desk research.
- **Your own work.** `fault-planter` breaks code by rule and counts what the tests catch, but does not know which behaviour it broke. In six of the eleven builds of run 3, a fresh agent trying to break the finished program found the worst faults after all checks had passed.
- **Published numbers** in your software factories research: a fresh agent working from the specification caught 95% of 46 planted faults, and the builder's own tests 85%. Tests that lock a bug in can still score near perfect when faults are planted by rule.

## Desk research

Two parts, each a page with sources. For every tool: what it takes as the truth, how it finds divergence, what a person has to keep up, and why people drop it.

1. **Tools that work from a specification with agents,** and anything that infers one from code. Is one of them already what you want?
2. **What makes a test good, and how far a model can judge that.** Also why teams give up on requirements tracing and on Cucumber.

## Spikes

Each has a result that would make me say no. All work on copies.

| # | Question | How | It says no when |
|---|---|---|---|
| 1 | How much of the intent can an agent infer, and what does it invent? | It sees worktree-tool and knowledge-base without their design records. We compare its file with the feature list written before each was built. | It misses a third of the list, or one entry in ten is false. |
| 2 | Is an agent right when it says a test would catch the feature breaking? | Ten entries of phactory's features page, drawn at random. One agent judges their tests. Another, who does not see the verdicts, breaks each feature in a copy and runs the tests. | It is wrong on more than two of ten. |
| 3 | Do two agents agree? | The judging of spike 2 again, with a fresh agent. | They differ on more than two of ten. |
| 4 | Does an agent find divergence? | I plant some in a copy: a feature removed, one added, a document that says something else. A fresh agent looks, and does not know how many there are. | It misses a third, or most of its report is noise. |
| 5 | What does a whole pass cost, and would you read the result? | One agent does all the steps on worktree-tool from a one-page instruction. | It takes over an hour, or the report is too long to read. |

Spike 2 matters most. If an agent's word about a test cannot be trusted, the framework has to break things to find out, and that is a slower and larger thing.

## What it takes

About 90 minutes to two hours, with at most two agents at once, all on Opus. That is an estimate. I will report the tokens and minutes of each agent, since that is part of the answer.

## What this cannot show

- Ten entries and two projects can show that something fails. They cannot show how often it works.
- One model builds, judges and compares. Two runs that agree are not two independent opinions.
- Agents built all three projects. One that people wrote over years may say much less about what it is for.

## Questions for you

1. **Are these the right projects?** I propose phactory, worktree-tool and knowledge-base. If you name one that people wrote, I would swap it for knowledge-base in spike 1. There would be no earlier feature list to compare with, so you would correct the inferred file yourself, about ten minutes.
2. **Should Allium get a hands-on trial?** I recommend yes, as a sixth spike on worktree-tool: about 20 minutes more, and it tells us whether to build at all. It means downloading it into this repository's `tmp` folder.

## What comes after

A note on what held and what broke. Then the decisions, three at most, together with the page on what this could be, and I stop for you again. Then a plan, and I stop again. Nothing is built before you approve the plan.

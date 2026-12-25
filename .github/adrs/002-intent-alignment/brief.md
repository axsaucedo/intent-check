> **Corrected on 2026-12-25, on the owner's word: "This time I do want to validate the research / ADR piece before we move towards implementation. Ensure you are following /workflow-automations:repo-new-adr-rpi."** Where the text below differs, this holds:
>
> - Every `proposed-*.md` waits for the owner's own approval before its work starts. No worker reviews or approves one in his place.
> - First `research/proposed-research.md`, then stop. No spike and no desk research before he approves it.
> - After the research: a findings note for the round, then `adrs/proposed-adrs.md` together with `WHAT-IT-COULD-BE.md`, then stop. Three ADRs at most, each decision with one-line options and a recommendation, marked proposed until he has decided.
> - Then `plan/proposed-plan.md`, then stop. No build before he approves the plan.

# Brief: start again, as a framework for alignment with intent

From the overseeing session, on the owner's word of 2026-12-25. He is at the keyboard now, so this is not an unattended run: proposals wait for him.

## What he said

After reading the walkthrough of the current tool:

- "It sounds like an overcomplicated solution to a problem that can be project specific."
- "If this was less programmatic and more actual undeterministic with agent loop I could see more value. Otherwise this seems to be massively hardcoded."
- "For this project we need to start from scratch. I'd like to dump everything off here. Instead I'd like a framework that allows us to understand alignment with intent. Namely this could have multiple steps. One would be to set up an intent.md file, which in our case is the features.md. This should be inferred from either current functionality and/or docs. This should be the SSOT of expected behaviour. Then we should have utilities to validate divergence from this, including whether there are tests for validating this and whether there are not just tests but whether these tests to validate are good. Run an /rpi for this, and tell me what it could be."

## What to do

Use the `workflow-automations:repo-new-adr-rpi` skill in a new folder, `.github/adrs/002-intent-alignment/`. Run id for every commit of this work: `2026-12-25-intent-alignment`.

**This round ends with what it could be, not with a build.** He has approved doing the research now, so do not stop at `proposed-research.md` to wait: write it, commit it, and carry it out. Stop when you have:

1. the research with its spikes and a findings note;
2. `adrs/proposed-adrs.md` with the decisions he has to take, each with one-line options and your recommendation;
3. one page, `.github/adrs/002-intent-alignment/WHAT-IT-COULD-BE.md`, written for him: what the framework is in five sentences, the steps a person or an agent goes through on a real project, one worked example on a real project from start to end with real output, what is an agent and what is fixed code and why, what it costs to run, what it cannot do, and two or three shapes it could take (smallest useful, the one you recommend, the ambitious one).

Then tell him in the pane, in a short message, and wait. No plan and no build before he has answered.

## The problem to research

A project has behaviour somebody wants. The framework should make that explicit and keep checking the project against it:

1. **Set up the intent.** One file (`intent.md`; for phactory it is `adrs/features.md`) that is the single source of truth of expected behaviour. Inferred from what the project does today and from its docs, by an agent, then corrected by the owner. Research: what a good entry holds, how to infer it from code, tests, docs, commits and issues, how to show the owner what was guessed and how sure, how it stays the truth when the code moves.
2. **Find divergence.** Behaviour that the intent names and the project does not have; behaviour the project has that no intent names; docs that say something else.
3. **Are there tests for each intent.**
4. **Are those tests good.** Would the test fail if the behaviour broke? Where does its expected answer come from: a reference outside the project, or the agent that built the feature? Research what can judge this: planting faults (the fault planter exists at fault-planter, read its README and report), holdout checks written by someone who does not see the code, an adversary who tries to break the feature, an agent that reads the test and argues whether it proves the intent.
5. **What happens with the answer.** A report for a person, work for an agent, a gate before a merge.

## What we already know, as input and not as decisions

- The current tool in this repository is the fixed-code answer: a table parser, a text search for a reference's marker, word counting. Its one result worth keeping is that 21 of 22 tests of phactory that claim tmux never ask tmux. Treat its code as disposable. Do not build on it and do not delete it in this round; the plan may remove it.
- In run 3, in six of eleven projects, a fresh worker who tried to break the finished program found the worst faults after hundreds of checks had passed. Judgement by an independent agent worked. Fixed rules scored 6 of 16 in the friction miner where tools that let a model read the text did far better.
- The overseer's view, for you to test and not to assume: an agent judging an agent's tests is the weakness this is meant to remove, so the evidence (running tests, what passed, counts by source) should come from fixed code that the agent reads, every judgement should cite the file and line it rests on, and the judging agent should be a separate session that never sees the builder's reasoning.
- The owner's definition of a software factory: high-value sources, high-verification sinks, and in the middle an intent reconciliation loop, where what is reconciled is intent. This framework is a candidate for that loop. The research wiki is at .github/adrs/001-software-factories/research/ (read `concepts/software-factory.md`, `runs/run-3-lessons.md`, `runs/run-2-review.md`, `sinks/`).
- ph may get plugins. This could be one. See .github/adrs/001-software-factories/research/phactory/plugins/README.md. Do not design for it yet; say in one paragraph how it would fit.

## How to research

- **What exists.** Desk research with sources: requirements traceability (OpenFastTrace, Doorstop, which you know), specification by example and executable specifications (Cucumber, Gauge, Concordion), spec-driven development with agents (for example GitHub Spec Kit, Kiro, Tessl, OpenSpec, and whatever is current: check, these change fast), test quality (mutation testing, property-based testing, test smells), agents that review or generate tests, and anything that infers a specification from code. For each: what it treats as the truth, how it finds divergence, what a person has to maintain, and why people drop it. If a page will not load with a plain fetch, use a real browser, read-only, and do not report it as unchecked.
- **Spikes on real projects, read-only.** Hands-on, each testing one question with the smallest thing that can:
  - Infer an intent file for a project that has none, from its code and docs, with an agent. Use one or two of the run 3 projects, read-only, for example worktree-tool and knowledge-base. They have a research page with intents written before the build (`.github/adrs/001-*the research page) that the inferring agent must not see: compare what it infers with that page. How much does it get, what does it invent?
  - For phactory, whose features page exists (frozen copy in `tests/real/` here; the live repository is at agentic-multiplexer, read-only): have an independent agent judge for ten intents whether their tests would catch the feature breaking, with file and line. Then check its verdicts against something that is not an opinion, for example by breaking the feature in a throwaway copy and running the test. How often is the agent right?
  - Run the same judgement twice with fresh agents. How much do two runs agree? That is the price of the non-determinism he asks for.
  - What does one pass over a project cost in time and tokens?
- Workers are subagents on the Opus model, two at once at most, each with a brief that carries the run id and the rules. The agent in a spike is such a subagent; no API keys and no other model.

## Rules

- All rules of `.github/copilot-instructions.md` hold: worktree and merge, very small commits with a conventional subject and a body that says why and how it was verified, the run trailer, no listing of variables, no `cd` in shared commands, temp files in `./tmp`, stop what you start.
- Other repositories are read-only. Work on copies under `./tmp` when a spike has to change or break something. Never touch the owner's ph, his notes, his sessions or any live service.
- Absolute paths in everything you write for him to run.
- Say what you ran, what a worker reported, and what nobody ran, separately. Say plainly where a spike failed or showed the idea does not work: that is a result.
- Time: aim for 90 minutes. If research is not done by then, write the page with what you have and say what is missing at its top.

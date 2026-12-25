# Proposed decisions: alignment with intent

**Status: proposed. Nothing here is decided until you say so.** They rest on [the findings](../research/round-1-findings.md). What it would look like is in [WHAT-IT-COULD-BE.md](../WHAT-IT-COULD-BE.md).

## ADR-001: What the framework is

In the trials one agent with a one-page instruction did all four jobs as well as the best tool.

- **a) Two skills and no program (recommended).** One infers the intent, one checks the project against it. Each is a page of instructions. Little to maintain, but the result differs a little from run to run.
- b) Adopt a tool. allium found the most beyond the planted faults, but leaves you a specification of 1,869 lines to keep true.
- c) A program with fixed rules, like the present one. The same answer each time, but fixed code alone found none of the ten faults.

With a) the present `intents` program is no longer needed, and the plan would remove it.

## ADR-002: What the intent file is

- **a) One page, `INTENT.md`, that you correct (recommended).** 15 to 25 numbered sentences on what a user can rely on, each with its source. The agent writes the first version and may only propose changes after that. It stays readable, and leaves out details.
- b) A model in many files, as pdd-kit makes. It found the landing bug that the page missed, but it was 78 files.
- c) A formal specification, as allium makes. The most exact, and you would not read it.

A page that exists already, such as phactory's `adrs/features.md`, is used as it is.

## ADR-003: How a check is done and what it may do

A fresh session does it, one that did not build the project. It reads, runs the program and the tests in a copy, and changes nothing.

**How it judges the tests:**

- **a) By reading, and by breaking features when you ask for it (recommended).** The verdicts from reading held against 28 real breaks. Breaking 14 entries took most of an hour.
- b) By breaking every feature, every time. The strongest proof, and the slowest.
- c) By reading only. The quickest, but you never get proof.

**What happens with the answer:**

- **a) A report for you (recommended to start).** At most ten broken promises on top, each marked with the side that is wrong: the code, the intent, or not decided. The rest goes below.
- b) Work for an agent: it fixes what you marked as wrong in the code.
- c) A gate before a merge. Two runs do not agree fully, so it would sometimes stop good work.

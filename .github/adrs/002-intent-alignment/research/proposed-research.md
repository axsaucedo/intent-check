# Proposed research: alignment with intent

**Status: approved by the owner on 2026-12-25, with one steer:** "On the projects, yes fine. But I don't want to overcomplicate it. It's the main workflows I had already hinted at, so tell it to focus on the research but to do on that. Then come back with the proposed ADRs based on the thorough research."

What that changes below:

- Every tool is run and scored on the four jobs A to D only. A tool that touches none of them is cut.
- Spike 4, combining tools, is dropped.
- Codex and Copilot do not run, since no code goes to OpenAI or GitHub. Only Claude Code's own review does.
- Every downloaded tool runs in a sandbox: no network where it needs none, no writes outside `tmp/trials`, no reading of `~/.claude`, `~/.codex` and `~/.copilot`. The refusal is tested before the first tool runs.

**The question:** does something out there already do what you described, and does it beat one fresh agent with a one-page instruction? We find out by running the tools on your projects, not by reading about them.

What you described: (A) infer the intent file from a project, (B) find where project and intent diverge, (C) see whether each entry has tests, (D) see whether those tests are good.

## Order of work

| Step | What | Time |
|---|---|---|
| 1. Discovery | Finish the wide search. Today's first pass is below, from GitHub, package pages and READMEs. If something better turns up, I ask you before I swap it in. | 45 min |
| 2. Bench | Plant the faults and commit the answer key before any tool runs. | 45 min |
| 3. Baseline | One fresh agent with a one-page instruction and nothing else, on the bench, twice. The instruction is frozen before the first trial. | 30 min |
| 4. **Trials** | **Ten tools on the same two projects, two at a time.** 45 minutes at most for each; what does not work by then is recorded as that. | 4 to 5 h |
| 5. Spikes | The five below, shaped by what the trials showed. | 1.5 to 2 h |
| 6. Findings | One table of all tools, the real output of each, and a page on what held. | 45 min |

**In all 8 to 10 hours of my time, so most of a day.** These are estimates. After the baseline and the first two tools I tell you the real minutes and tokens, so that you can cut the list.

## The bench

| Project | What is known |
|---|---|
| Copy of `worktree-tool` | The 14 features written before it was built. Ten planted faults, two of each: a feature removed, a feature added, a document that lies, a test that asserts nothing, a test that locks a bug in. |
| phactory: its frozen page and 220 workflows, with the code of the same commit | 22 tests claim tmux, and 21 of them never ask it. |

For each tool I record: setup time, what I had to write or keep up, what it produced, faults found, things it invented, minutes, tokens, and where it broke. A tool is scored only on the jobs it claims, A to D. **If none beats the baseline, the findings say so.**

## The ten to run, and everything I want to download

All of it goes under `tmp/trials`, with caches and settings there too, and nothing into your own setup. Packages also pull in their dependencies.

| # | Tool | Jobs | Source and version | Installed by |
|---|---|---|---|---|
| 1 | **Spec-to-code compliance,** Trail of Bits. One agent for each requirement, and two more try to refute each finding. | B | github.com/trailofbits/skills at `c8b8821` (plugin 2.0.2) | git clone |
| 2 | **pdd-kit.** Maps a repository into a product model you approve, then checks the code against it. Nearest to your words. | A, B | npm `pdd-toolkit` 0.40.0 | npm |
| 3 | **Allium.** Code to specification, divergence both ways, tests from it. | A, B, C | github.com/juxt/allium at `6814436`; crate `allium-cli` 3.10.0 | git clone, cargo |
| 4 | **Linked-Intent Development.** One agent rebuilds the code from the spec, another the spec from the code, and it compares. | A, B | github.com/jszmajda/lid v1.5.0 | git clone |
| 5 | **Spec Kit** with its sync extension. The most used; the extension reports drift and writes missing specs. | A, B | PyPI `specify-cli` 1.5.1; github.com/bgervin/spec-kit-sync at `f8c4f72` | uv, git clone |
| 6 | **BMAD Test Architect.** Traces requirements to tests and scores test quality. | C, D | github.com/bmad-code-org: test-architecture-enterprise v4.10.3, BMAD-METHOD v7.3.0 | git clone |
| 7 | **pr-test-analyzer,** Anthropic's agent that rates tests by the faults they would miss. | D | github.com/anthropics/claude-plugins-official at `c9308d8` | git clone |
| 8 | **cargo-mutants.** Breaks Rust code by rule and runs the tests. No model. | D | crate `cargo-mutants` 27.1.0 | cargo |
| 9 | **spec-drift.** Fixed code for Rust: documents that name missing things, and tests that do not check what their name says. | B, D | crate `spec-drift` 0.2.0 | cargo |
| 10 | **The built-in reviews** of Claude Code 2.1.358, Codex 0.180.0 and Copilot 1.0.130, given the planted change. | B, D | already on this Mac | nothing |

The bench adds one more in job D without a download: your own `fault-planter`.

## Looked at and cut

| Tool | Why it is not run |
|---|---|
| OpenSpec 2.4.2 | Its check compares one change with its own proposal, not a project with its intent. First reserve. |
| Kiro, Tessl, Entalpa | An account or a hosted service. I read their documents and what users report, and mark it as read, not tried. |
| jev-spec | Sends code to a paid model behind an API key. |
| Mutahunter 1.3.2 | Wants a model key, and its last package is from April 2025. Spike 2 covers a model that plants faults. |
| mutmut 3.8, Hypothesis agents | For Python. The products on the bench are Rust. |
| Meta's ACH | A paper. I found no public code. |
| Qodo Cover | Writes tests for coverage. Last release May 2025. |
| spec-drift by SaintsLuis, specsync, livespec, spec-drift-mngr | Fixed links between ids and code, which you called hardcoded. Number 9 stands for this kind. |
| Pituitary | Compares documents with each other more than with behaviour. |
| Cucumber, Gauge, Concordion | You write the examples by hand. Read only: why teams drop them. |
| OpenFastTrace, Doorstop | We ran both for the first tool. They check that links exist. |

## The spikes, after the trials

| # | Question | It says no when |
|---|---|---|
| 1 | How much intent can an agent infer, and what does it invent? The best tool of job A against the baseline, on a second project, `knowledge-base`. | It misses a third, or one entry in ten is false. |
| 2 | Is an agent right that a test would catch a feature breaking? Ten phactory entries drawn at random; another agent, who does not see the verdicts, breaks each feature and runs the tests. | It is wrong on more than two of ten. |
| 3 | Do two runs agree? The judging of spike 2, by a second fresh agent. | They differ on more than two of ten. |
| 4 | Do the best parts of the tools work better together than any one alone, on new planted faults? | No gain over the best single one. |
| 5 | What does a whole pass cost, and would you read the report? | Over an hour, or too long to read. |

## What this cannot show

- I plant the faults, write the baseline and keep the score, so I could favour the baseline. The answer key is committed first, and every raw output is kept so that you can check me.
- Ten faults in one project and one known fact about another rank tools roughly. A difference of one or two means nothing.
- cargo-mutants runs only Rust tests, and worktree-tool's checks are Python. I have to wrap them, and that effort counts against it.

## What I need from you

1. **The download list:** all ten, or which ones not?
2. **Codex and Copilot:** may they review a copy of worktree-tool under your logins? Its code then goes to OpenAI and GitHub. If not, only Claude Code's review runs.
3. **Your Claude usage:** the trials run as Claude sessions on your account, on Opus. Number 1 alone starts an agent for each requirement, so I cap it at 20 requirements. Is that all right?

After the findings I write the proposed decisions, three at most, with the page on what this could be, and stop for you again.

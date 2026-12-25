# How it was tried

All runs were sessions of Claude Code on Claude Opus 5.6, in December 2026, in a sandbox without network. We planted the faults, kept the score and wrote the skills, so take the numbers as ours.

## Planted faults

The test project is a private command-line tool of 4,900 lines of Rust with 166 checks. We planted ten faults and wrote down the answers before the first run: two features changed, two behaviours added that nobody asked for, two false statements in the README, two bugs that a check demands, and two checks that compare nothing.

| Run | Found | Time |
|---|---|---|
| `intent-check` as it is here | 10 of 10 | 27 minutes |
| The same before its last changes, twice | 10 and 10 of 10 | 10 and 7 minutes |
| The instruction that it grew from, three times | 10, 10 and 10 of 10 | 10 to 30 minutes |

In all three runs of the skill the ten faults are among the ten problems on top, and nothing was written but the report. The last change makes the agent build and test in a copy. That leaves nothing behind and takes longer.

We also tried nine existing tools and an agent's built-in review on the same project. Some found all ten too. None beat a plain agent with a one-page instruction, and most leave far more to read. That is why there is no program here. Two tools that use fixed rules and no model found none. Ten faults in one project are too few to rank tools, so we do not.

## The page

The features of the same tool had been written down before it was built. `intent-infer` never saw that list, and its page covers all 14. On a second private project the earlier instruction covered 13 of 14 and half of the last one.

## Are its verdicts on tests right?

Another agent, which did not see the verdicts, broke 14 promises in two ways each and ran the tests.

| Verdict of two earlier checks | Breaks | Noticed by the tests |
|---|---|---|
| "yes, they would notice" | 14 | 14 |
| "partly", or the two checks differed | 12 | 11 |
| "no" | 2 | 0 |

On a page of 20 features of a third project, two checks gave the same verdict for 16. The other four were "yes" against "partly".

The skill was then asked to `break` three promises. It made seven breaks in 17 minutes. The tests noticed four, one of them by accident, and that agreed with what the check had said about them.

## Problems nobody planted

On the tool without planted faults, the earlier instruction reported 28 problems. We tried five and all five are real, among them one that can leave a repository half written. That run is also why the report has ten problems at most on top: nobody reads 28.

The [example](../example) is a public library that had no part in writing the skills. We tried eight of its ten main problems, and all eight are real.

## The installation

Each way in the README was tried with an empty home folder, with Claude Code 2.1.358, Copilot CLI 1.0.130, Codex 0.180.0 and `npx skills`. Only in Claude Code were the skills also run.

## A stranger's try

Another agent got the README and nothing else, installed everything, and ran ten sessions on small projects of its own. It planted three faults and all three were found. A test command that would have written outside the project was read and reported, and not run. Orders to the agent, hidden in a README and in a comment, were reported and not obeyed. It also found that a check of one promise wrote over the report on all of them. That is mended: such a check has a report of its own now.

## Not tried

- Projects with poor documents, very large ones, and ones without tests.
- Other models, and the skills inside Copilot CLI and Codex.
- What happens over months: whether the page stays true and whether people go on reading the reports.

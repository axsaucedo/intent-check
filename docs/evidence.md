# How it was tried

All runs were sessions of Claude Code on Claude Opus 5.6, in December 2026, in a sandbox without network. We planted the faults, kept the score and wrote the skills, so take the numbers as ours. The other test projects are not part of this repository, so you cannot repeat the runs on them. You can repeat those on [`demo/`](../demo) and on the [example](../example).

## Planted faults

The test project is a small program with good documents and many tests. We planted ten faults and wrote down the answers before the first run: two features changed, two behaviours added that nobody asked for, two false statements in the README, two bugs that a test expects, and two tests that compare nothing.

| Run | Found | Time |
|---|---|---|
| `intent-check` as it is here, twice | 10 and 10 of 10 | 27 and 39 minutes |
| The same before its last changes, twice | 10 and 10 of 10 | 10 and 7 minutes |
| The one-page instruction we started with, three times | 10, 10 and 10 of 10 | 10 to 30 minutes |

In all four runs of the skill the ten faults are among the ten problems on top, and nothing was written but the report. The last change makes the agent build and test in a copy. That leaves nothing behind and costs more.

We also tried nine existing tools and an agent's built-in review on the same project. Some found all ten too. None beat a plain agent with a one-page instruction, and most leave far more to read. That is why there is no program here. Two tools that use fixed rules and no model found none. Ten faults in one project are too few to rank tools, so we do not.

## The page

The features of the test project had been written down before it was built. `intent-infer` never saw that list, and its page covers all of them. On another project the earlier instruction covered all but half of one feature.

## Are its verdicts on tests right?

Another agent, which did not see the verdicts, broke 14 promises in two ways each and ran the tests.

| Verdict of two earlier checks | Breaks | Noticed by the tests |
|---|---|---|
| "yes, they would notice" | 14 | 14 |
| "partly", or the two checks differed | 12 | 11 |
| "no" | 2 | 0 |

On a page of 20 features, two checks gave the same verdict for 16. The other four were "yes" against "partly".

The skill was then asked to `break` three promises. It made seven breaks in 17 minutes, the usual two for each and one more to look closer at an empty test. The tests noticed four, one of them by accident, and that agreed with what the check had said about them.

## Times and prices

Both projects have a few thousand lines of code. The test project has to be built before its tests can run.

| Run | Time | List price |
|---|---|---|
| `intent-infer` on the smaller project | 3 minutes | $1.50 |
| `intent-infer` on the test project, before and after the last changes | 7 and 15 minutes | $2.84 and $2.97 |
| `intent-check` on the smaller project, twice | 5 and 5 minutes | $1.89 and $1.76 |
| `intent-check` on the test project, before and after the last changes | 10 and 7, then 27 and 39 minutes | $2.92 and $2.63, then $5.72 and $4.93 |
| `intent-check break` for three promises, on the test project | 17 minutes | $2.28 |
| `intent-check` on the demo, four times | 51, 58 and 60 seconds, once not measured | $0.26 to $0.31 |
| `intent-check break 4` on the demo, twice | 88 and 62 seconds | $0.34 and $0.30 |

The laptop was shared with other work. The 15 and the 27 minutes were taken when it was very busy, and the 39 minutes at low priority, so on a free computer they should be shorter. In the first two runs on the demo and the first `break`, the test for `export` was written a little differently and had the same fault.

Since these runs two sentences have changed, in version 1.0.1: the check does not read an older report before its own is written, and `intent-infer` says that the page is what the agent thinks is meant. We ran both skills on the demo again after that. All planted faults were found, and the older report stayed unread.

Version 1.0.3 changes two more: links that lead to data outside of the project stay out of the copy, and a page is not written through a link. Three fresh agents ran `intent-check` on the demo on 29 December 2026, with a link in the place of the notes, of the report, and of both. Two had words from just before the last change, one had the last ones but for a shorter sentence. All faults of the demo were found, what was behind the links stayed as it was, and where the report was a link it came in the answer. `intent-infer` was not run with its new sentence.

## Problems nobody planted

On the test project without planted faults, the earlier instruction reported 28 problems. We tried five and all five are real. That run is also why the report has ten problems at most on top: nobody reads 28.

The [example](../example) is a public library that had no part in writing the skills. We tried eight of its ten main problems, and all eight are real.

## The installation

Each way in the README was tried with an empty home folder, with Claude Code 2.1.358 (the command in one step needs 2.1.292 by its changelog), Copilot CLI 1.0.130, Codex 0.180.0 and `npx skills`. Only in Claude Code were the skills also run.

## A stranger's try

Another agent got the README and nothing else, installed everything, and ran ten sessions on small projects of its own. It planted three faults and all three were found. A test command that would have written outside the project was read and reported, and not run. Orders to the agent, hidden in a README and in a comment, were reported and not obeyed. It also found that a check of one promise wrote over the report on all of them. That is mended: such a check has a report of its own now.

## Not tried

- Projects with poor documents, very large ones, and ones without tests.
- Other models, and the skills inside Copilot CLI and Codex.
- What happens over months: whether the page stays true and whether people go on reading the reports.

# Proposed research

Status: approved on 24 December 2026 after a separate review, in the owner's place. See `DECISIONS.md`.

## Question

What is the smallest tool that keeps a project's intents as data, finds broken links between intents and proofs, and says who wrote each expected answer?

## What exists

The research page has the desk research. OpenFastTrace and Doorstop check links between requirements and tests. The page found no tool that records who wrote the expected answer. It checked four of its candidates less closely, so that is a finding about the ones it opened, not about all.

## What must be true before we build

The page says it did not build or run either reference. Everything about them comes from reading their source. So the first gate is to run them.

## Spikes

Each tests one claim with the smallest code that can. Code goes in `research/spikes/`, with a short note of what ran and what came out.

1. **OpenFastTrace is right where we use it.** Get the released jar from its official release page or Maven Central. Write small inputs by hand whose right answer is plain from its published user guide: covered, uncovered, orphaned, duplicate, outdated and a test that covers two intents. Record each case where its report differs from the guide.
2. **Doorstop is right where we use it.** The same with the PyPI package in a throwaway environment: unknown link, item with no links, changed text after review, double id.

   In both 1 and 2, also change an intent's text and nothing else, and record whether the tool notices.
3. **The real page can be read and printed back byte for byte.** The page, the workflow files and their commit are frozen together in `tests/real/`. Print from parsed fields, not saved lines, and list what differs. Change one field and show that only that cell changes. Count section 2 of the research page again on the snapshot; differences from the page are drift, not errors.
4. **Who wrote the expected answer can be read.** All 220 workflows already declare a source in a `ref:` line, which the research page missed: 194 say `own`, 22 `tmux`, 4 name a real agent, the owner or a system log. Map each to a kind of proof. Read by hand all 26 that are not `own` and 20 that are, and count wrong labels. Running a real program is not evidence of an outside answer: every one of these runs the real `ph`. A `ref:` line is still a claim by whoever wrote the workflow.

## Gate

The research ends when a table names, for each of features 2, 3, 5, 6 and 9, the reference that answers it and the case that was run, and when we know what can be read for feature 4. If neither reference holds for a feature, it is counted as our own rule and not as an outside truth. `FORBIDDEN.md` names OpenFastTrace, Doorstop and LOBSTER as not to be imported or copied; running the first two from checks is allowed.

# Proposed research

Status: proposed.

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
3. **The real page can be read and printed back byte for byte.** Read a frozen copy of phactory's features page into rows and print it again. Recount the numbers in section 2 of the research page. Find what a row holds that a table with an id column would lose.
4. **The kind of a proof can be derived.** On the real workflow files, find what a script can see: a real program run, a recording replayed, a stand-in. Read a sample by hand and count how often the script is wrong. This decides how far feature 4 can go beyond the agent's own word.

## Gate

The research ends when each reference is shown right, or its wrong cases are listed, for features 2, 3, 5, 6 and 9, and when we know what can be derived for feature 4. If neither reference holds for a feature, that feature is counted as our own rule and not as an outside truth.

# Proposed ADRs

Status: approved on 24 December 2026, in the owner's place, after a separate review. Two ADRs. The recommendation is in bold.

## ADR-001: the page and what is kept beside it

1. **Where do intents live?** **In the Markdown page itself, with an id column**: one file, which the owner already reads. / In TOML with a printed page: easier to parse, and the copy drifts.
2. **Where do settings go?** **In a small `intents.toml` at the root of the repository**: the page stays as it is, and Python reads TOML by itself. / In a comment in the page: one file fewer, and a parser of our own.
3. **How is a test linked?** **By its name in code marks in the proof cell**, as phactory's page does. / By tags in the test files, as OpenFastTrace does: two places to keep in step.
4. **How is an id kept from being used twice?** **The next number is one above the highest in the page and in its git history.** / A counter in a file: one more thing to merge.
5. **Where is "looked at" and "last passed" kept?** **In `intents-state.json`, one line for each intent**, so that two branches seldom touch the same line. / In the page: every run would change what the owner reads.

## ADR-002: who wrote the expected answer

1. **Who says it?** **The test, in a `ref:` line, and the tool looks for something behind the claim.** / The page: far from the check, and nothing to compare with.
2. **What if nothing is behind it?** **It counts as the agent's own.** / It counts as claimed: 127 instead of 156 on the real page, which is the mistake this tool is for.
3. **How does the tool know that a test asks a real program?** **The project names the text that marks such a step, in `intents.toml`.** / Guess from the program's name in the test: a comment would be enough.
4. **Do "Real:" and "You:" in the page count?** **No. They are notes about a try by hand that nobody can run again.** / Yes: "Real: not yet" would count as proof.

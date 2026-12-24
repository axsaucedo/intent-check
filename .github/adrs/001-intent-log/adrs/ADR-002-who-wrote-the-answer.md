# ADR-002: who wrote the expected answer

Status: proposed.

A test is only as good as its expected answer. If the agent that built the feature also wrote the answer, the test shows that the two agree, not that the product is right.

## The claim

A test says where its expected answer comes from in the first line that has `ref:`, usually a comment.

| Line | Kind | Something is behind it when |
|---|---|---|
| `ref: program NAME` | a real program, run live | the test has a step that asks this program |
| `ref: recording PATH` | recorded real data | the file exists, seen from the root |
| `ref: spec URL SECTION` | a published specification | there is a web address and a section |
| `ref: owner DATE "QUOTE"` | the owner's own word | there is a date and a quote |
| `ref: own` | the agent's own | it needs nothing |
| no line | none | |
| anything else | unclear | never |

`ref: NAME` alone means a program when `intents.toml` has that name. A line that begins with "the owner" is the owner's word. phactory's tests are written this way.

`intents.toml` gives, for each program, a text that marks a step that asks it, such as `tmux = "tmuxcopy"`. The text must be in a line of the test that is neither the `ref:` line nor a comment, that is, a line that begins with `#` or `//`.

## The verdict

- A test is **outside** when its claim is a program, a recording, a specification or the owner, and something is behind it. Otherwise it is **own**.
- An intent is **outside** when at least one of its tests is. It is **own** when it has tests and none is outside. It is proved by **nothing** when it has no test.
- The tool shows the claim and the verdict side by side. The first line of every report for a person counts intents by the verdict.
- "Real:" and "You:" in the proof cell change nothing. They tell of a try by hand.

## What this cannot see

The tool cannot tell whether the owner said it, whether a recording is real, whether a test compares with the answer it asked for, or whether a number in a test was once copied from the program. A marker can be put in a test to please the tool. The verdict means "a script found something behind the claim", and the README says so. These rules have no outside reference. They are ours.

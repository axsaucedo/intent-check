# Round 1 findings

24 December 2026. Four spikes ran. The notes are in [spikes/](spikes/). No second round is needed.

## Which reference answers which feature

| Feature | OpenFastTrace 4.12.1 | Doorstop 3.2 | Our own rule |
|---|---|---|---|
| 2. Mistakes in the file | double id (`duplicate`), unknown test (`orphaned`) | unknown link, empty text | bad id, broken row, line numbers |
| 3. Intents nothing proves | yes (`uncovered`) | yes (`intent nothing links to`) | |
| 5. Tests that prove no intent | only a test that names an unknown intent | yes (`test that links to nothing`) | |
| 6. Intents a test belongs to | yes (`one-test-two-intents`) | no | |
| 9. Text changed since the proof was looked at | no | yes (`intent text changes and nothing else`) | |

Links point from the intent to the test in our page and from the test to the intent in both references. The converter turns them round, so a proof that names a missing test has to be sent as a test item that does not exist. Neither reference has that mistake as such: the converter's direction is our reading.

## What held

- The real page prints back byte for byte from parsed fields: 161 rows, 31,590 bytes.
- Both references are right about links, once the converter sends clean ids.

## What broke

- **The research page's numbers are old.** The page has 161 intents, not 146.
- **Labels cannot be trusted.** Every workflow has a `ref:` line. Of 22 that say `tmux`, one compares with tmux. By the labels 127 intents are proved only by the agent's own answers. By what the steps do it is 156 of 161.
- **OpenFastTrace drops what it cannot read, in silence and with exit 0.** The converter counts what it sent and what came back.
- **Doorstop rewrites and stages files while it checks.** It only ever runs on throwaway repositories, with many cases in one process.

## What it means for version 1

Feature 4 stays, and becomes stronger than the research page hoped. It reports what a test claims and what a script can see behind the claim, and the second number comes first.

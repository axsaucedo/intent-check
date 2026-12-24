# Where our answers and a reference differ by design

The builder of the tool does not change this file. A new difference is a finding until somebody who does not build the tool writes its reason here.

## Proposal for intents.toml

```toml
page = "intents.md"
tests = "tests/checks/c*.py"        # helpers.py and the other shared files are no tests
run = "uv run --quiet python {path}"

[programs]
openfasttrace = "run_openfasttrace("
doorstop = "run_doorstop("
```

Each marker is the text of the call, with its bracket. The import has no bracket, so a check that only imports the call has nothing behind its claim.

## OpenFastTrace

| Where | OpenFastTrace | Ours | Why |
|---|---|---|---|
| Direction of a link | from the test to the intent | from the intent to the test | We send both directions, as items of other types. `test` covers `intent` answers what nothing proves, double ids and which intents a test belongs to. `row` covers `target` answers which names are no test and which tests no row names. That the second direction means this is our reading. |
| Double id | every item with the id is a `duplicate` | each row after the first is a mistake | We compare the number of rows less one. |
| Double id and "nothing proves it" | all of them lack a test, even when a test names the id | each row is judged by its own proof | Ids that stand twice are left out of that comparison alone. |
| Link to a double id | `ambiguous` | the test belongs to that id | Counted as a link. |
| Names it cannot read | dropped in silence | a mistake | Only safe made-up names are sent, and items and links are counted both ways. Bad ids are checked by our own rule. |
| Empty text | ok | `missing-field` | Not planted there. Doorstop answers it. |

## Doorstop

| Where | Doorstop | Ours | Why |
|---|---|---|---|
| Direction of a link | from the child to the parent | from the intent to the test | Each case is two projects, one for each direction, as above. |
| Double id | cannot exist, the id is the file name | a mistake | Not planted there. OpenFastTrace answers it. |
| Test that names only an unknown intent | an unknown link and not an unlinked test | cannot be written in our page | Broken links are sent only in the direction from row to test. |
| Empty how or proof | has no such fields | `missing-field` | Checked by our own rule. |
| Which intents a test belongs to | prints no list | `intents tests` | Not compared. OpenFastTrace answers it. |
| Levels | a warning for two items at one level | no levels | The check is off. |

## Neither says

The line of a mistake, ranges, bad ids, broken rows, double tests, and who wrote an expected answer. Lines are compared through the generator, which knows on which line it wrote each row. The rest is checked by our own rules.

# Spike 1: OpenFastTrace

Run on 24 December 2026. Question: is OpenFastTrace (OFT) right in the cases where we want to use it as a reference?

**Answer: yes for links between intents and tests, if the converter sends clean ids. No for bad files and for changed text.**

## What ran

- OFT 4.12.1, `https://github.com/itsallcode/openfasttrace/releases/download/4.12.1/openfasttrace-4.12.1.jar`, Java 17.0.6.
- sha256 `c2fada67389e8af202d60c78bf007c8134d3b96a735705d05f52b56993eec529`. The release's own checksum file and the jar on Maven Central have the same one.
- 21 hand-written cases in [openfasttrace/cases/](openfasttrace/cases/). Run them with `python3 run.py <jar>` in [openfasttrace/](openfasttrace/). The jar is not in the repository.
- The expected answers come from the user guide at tag 4.12.1. The pages used are the broken branches page, the console and XML report pages, and the id rules. **They were written down after a first run of most cases, so they are not a blind prediction.** Five cases the guide does not settle are marked as our own wish in `run.py`.

## What came out

16 cases can be judged by the guide. 12 match it. 4 have one extra finding. No finding the guide promises is missing.

| Difference | Case | Is it wrong? |
|---|---|---|
| A test that covers another revision is `outdated` or `predated`, and also `orphaned` for the revision it names | `outdated`, `outdated-and-good`, `predated` | The guide does not mention it. It can be defended, since the revision is part of the id. |
| Two intents with one id are also reported as lacking a test, though a test names that id | `duplicate` | The guide does not say. The test gets `ambiguous`. |

The five other cases show where OFT is quiet or surprising. All five matter to a converter:

| Case | What OFT does |
|---|---|
| `bad-name`: intent named `1list` | Drops the intent. No message, exit 0. |
| `bad-reference`: test covers `1gone` | Drops the link. No message, exit 0. |
| `missing-text`: intent with no text | Calls it ok. |
| `id-in-text`: an id in backticks alone on a line of the text | Starts a new item there. The first intent loses its `Needs` line. |
| `heading-in-text`: a Markdown heading in the text | Ends the item there, with the same loss. |

Also seen, outside `run.py`:

- An input path that does not exist gives a warning, `ok - 0 total` and exit 0. A `.txt` file is ignored, with the same result and no warning.
- The built-in help lists the colour scheme `black-and-white`. OFT rejects it. `black_and_white`, as in the guide, works.

## Which features it answers

| Feature | Does OFT answer it? | Case that shows it |
|---|---|---|
| 2. Every mistake in the file, with its line | **Partly.** Double id and unknown target: yes. Missing field and bad id: no. The same name with two revisions is not a double id. The plain report has no line numbers. | `duplicate`, `orphaned`; not `missing-text`, `bad-name`, `duplicate-other-revision` |
| 3. Intents nothing proves | **Yes.** | `uncovered`, `covered` |
| 5. Tests that prove no intent | **Partly.** A test that names an unknown intent is `orphaned`. A test that names none is `ok`; only its `out: 0 / 0` shows it. Calling that a mistake is our own rule. | `orphaned`; not `test-without-link` |
| 6. Intents a test belongs to | **Yes.** One `covers` line for each. | `one-test-two-intents`, `tag` |
| 9. Text changed after the proof was looked at | **No.** Changed text alone gives the same findings and exit 0. OFT only sees a revision number somebody raised. If our converter raises it, the answer is ours. | `text-changed`; `outdated` shows the revision half |

## Smallest input

Two Markdown files in one folder. The names `intent` and `test` are ours; OFT takes any ASCII letters.

```markdown
### Add
`intent~add~1`

You can add an intent.

Needs: test
```

```markdown
### a01
`test~a01~1`

Covers:
- `intent~add~1`
```

## Reading the result

- Use `trace -c black_and_white -v overview DIR`. It prints every item and link status, and leaves out the text. The parser is about 15 lines in `run.py`.
- Exit 0 is clean, 1 is a finding, 2 is a bad command line. The guide calls 1 an "OFT error", so do not take it for a crash. Exit 0 can also mean nothing was read.
- `-o aspec` gives XML with file and line. In the `orphaned` and `duplicate` cases it does not name those states: the orphaned test reads `COVERED`. Use it for line numbers only.
- One run took 0.4 to 0.8 seconds, five runs each, for 2 items and for 366 (146 intents and 220 tests). Starting Java is most of it, so put many random intents in one run.

## What a converter must watch for

- Give OFT made-up safe names and map them back. Names start with a letter, then letters, digits, `_`, `-` and `.`. Case matters. A space drops the item silently.
- Check that the number of items in the report equals the number sent. This catches dropped intents. Count links too, for dropped references.
- Leave the intent's text out, or replace it with a fixed sentence. OFT does not judge it, and it can break the item.
- Always write `Needs: test`. Without it an intent with no test is `ok`, and one with a test is `unwanted`.
- Keep every revision at 1. Then the extra `orphaned` of the first table cannot appear.
- Put the "lacks a test" that comes with a double id on the list of differences by design.
- A test that names one intent twice gives two `covers` lines.

## Not checked

Chains of more than two levels, `Depends`, status and tag filters, the HTML report, the Java API, and other versions. Whether OFT is right on our real page was not tried: the 366 items were made up.

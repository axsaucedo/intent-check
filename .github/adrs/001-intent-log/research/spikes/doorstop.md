# Spike 2: is Doorstop right where we use it?

Mostly yes, for single mistakes. One unknown link hides every mistake after it, and Doorstop never reports a double id. It holds for features 3, 5 and 9, for half of 2, and not for 6.

## What ran

Doorstop 3.2 from pypi.org, Python 3.13.7, macOS, on 24 December 2026. The source of truth is its own documentation at tag v3.2, mostly [Integrity Checks](https://github.com/doorstop-dev/doorstop/blob/v3.2/docs/cli/validation.md) and [Item Reference](https://github.com/doorstop-dev/doorstop/blob/v3.2/docs/reference/item.md). [cases.py](doorstop/cases.py) writes 37 small cases as throwaway git repositories, runs the real program and compares. Two full runs gave the same output except for the times. From the repository root:

```sh
uv venv tmp/venv && uv pip install --python tmp/venv/bin/python doorstop==3.2
python3 .github/adrs/001-intent-log/research/spikes/doorstop/cases.py tmp/venv/bin/doorstop tmp/cases
```

25 cases came out as documented, 5 differ, and 7 are cases the documentation says nothing about.

## Where it differs from its documentation

| Case | Documented | What happens |
|---|---|---|
| Link to an unknown item | An error on that link | The command line prints `ERROR: no item with UID: INT-nope`, names no test, and stops. Later items are not checked. |
| Two unknown links and two other mistakes | Four findings | The command line gives two. The scripting interface gives all four. |
| Link to an inactive item | An error saying so (level `ERROR`) | It counts as unknown, on both routes (two cases). |
| Item never reviewed | An `INFO` finding | Nothing. The check marks a new item as reviewed by itself. |

The stop comes from the search for cycles, which only the command line adds. It looks up each link before the link check does.

## What the documentation does not say

- **Double id.** The file name is the id, so one folder cannot hold two. The same file name in a subfolder is accepted with no finding, and the link takes one of the two texts. Two documents with one prefix stop the run with `multiple root documents`.
- **Numbers are compared as numbers.** `INT-001` and `INT-1` are one id. So are `INT-core-012` and `INT-core-12`: only one was linked and the other was not reported.
- **Double field in one file.** The last one wins and the first is gone from the file after the check.
- **Dashes in names.** The documentation forbids them, but hand-written files like `TST-d14-log` work. `-w` then adds noise about prefixes.
- **Case matters in a link.** `INT-ABC` does not find `INT-abc`.

## Changed text

- An intent's text changes and nothing else: Doorstop notices. It gives `unreviewed changes` on the intent and `suspect link` on each test that links to it, on every run until `review` and `clear`.
- It notices a line break, a double space and the case of one letter. It does not look at `header`.
- A reviewed test that gains a link gets `unreviewed changes`, though its text is the same.
- A text that changed before the first run is not noticed, because the first run stores the stamps.

## Features

| # | Does Doorstop answer it? | Case that shows it |
|---|---|---|
| 2 | Partly. Unknown link yes, but use the scripting interface or one unknown link per project. Empty text yes. Double id no. It knows no line numbers. | `link to an unknown item`, `two unknown links`, `item with no text`, `double id` |
| 3 | Yes: `no links from child document` | `intent nothing links to` |
| 5 | Yes: `no links to parent document`. A test whose only link is unknown gets the unknown link error instead. | `test that links to nothing` |
| 6 | No. It accepts a test with two intents, but the check prints no list of links. | `one test linked to two intents` |
| 9 | Yes, in two steps: `suspect link` names the test and the intent | `intent text changes and nothing else` |

## What a converter must watch for

- **Shape.** Two folders, each with a `.doorstop.yml` (`digits`, `prefix`, `sep: '-'`, and `parent: INT` for the tests). One YAML file per item with only `links` and `text` is enough. Doorstop fills in the rest.
- **It writes during a check.** The first run rewrites every item file and stages it with `git add`. `-F` does not prevent that for new items. Always convert into a throwaway git repository. No run here committed.
- **Feature 9 needs two states.** Write the old text, run once to store the stamps, change only the text, run again.
- **Pass `-L`.** Without it, items without a level give `duplicate level` warnings. The scripting interface has no such flag, so drop those lines.
- **Read stderr and stdout.** Findings are lines like `WARNING: TST: TST-b: no links to parent document: INT`. The level can be told apart, except that `-v` prints `INFO` lines without it. Exit code 1 means an error, 0 means none, warnings included. `-e` turns warnings into errors and gives 1.
- **Scripting interface.** `doorstop.build().get_issues()` gives every finding with its level. It must run in Doorstop's own Python as a separate program, because of `FORBIDDEN.md`. It does not look for cycles, and our two-level data cannot have any.
- **Ids.** Map our ids to plain numbers without leading zeros and keep the map, so two of ours never become one of theirs. Find double ids before converting.
- **Time.** On the command line, 146 intents and 203 tests took 13 to 17 seconds, and 1 to 2 seconds with `-F` after the first run. The laptop was overloaded, so these times are too high. Part of the cost is that Doorstop starts one `git add` process for each file it writes.
- **Many cases: one process.** [batch.py](doorstop/batch.py) checks 20 projects twice each in one Doorstop process, with `settings.ADDREMOVE_FILES = False` so that no git process starts. All 40 answers were right, nothing leaked from one project to the next, and it took about 1 second. Generated cases should run this way, not through the command line. Run it with `tmp/venv/bin/python .github/adrs/001-intent-log/research/spikes/doorstop/batch.py tmp/batch`.

## Not checked

Cycles, self links, external references, the Markdown item format, `publish`, the server, and other versions.

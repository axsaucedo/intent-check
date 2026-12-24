# intent-log

`intents` keeps what a project is supposed to do as data, in a Markdown page a person can read: each feature with an id, the why, how it is used, and the test that proves it. It finds broken links, and it says who wrote each expected answer: something outside, or the agent that built the feature.

It needs Python 3.11 or later and nothing else.

## Set up

Put `intents.toml` at the root of the project. The tool looks for it in the current folder and then upwards. All paths in it are seen from its folder.

```toml
page = "intents.md"                 # the page
tests = "tests/workflows/*.wf"      # the files that are tests
run = "make workflow NAME={name}"   # how to run one; {name} and {path} are filled in

[programs]                          # a text that marks a step that asks this program
tmux = "tmuxcopy"
```

The page has tables like this one. Everything around them is yours.

```markdown
## Tabs and panes

| Id | What you can do, and why | How | Proof |
|---|---|---|---|
| tabs-1 | Open a tab, in the folder you are in now. | `C-a c` | `d12` |
```

A test is named in the proof cell in code marks, by its file name up to the first dash or dot (`d12-keys.wf` is `d12`) or by its path. `` `z01` to `z03` `` names all from the first to the last. The test says where its expected answer comes from:

```
ref: program tmux
ref: recording tests/real/page.md
ref: spec https://example.org/spec section 4
ref: owner 2026-12-24 "floating is the one to keep"
ref: own
```

**A claim is only counted when a script finds something behind it**: a step that asks the program, a recorded file that the test opens, an address and a section. Otherwise the answer is the agent's own. The owner's word is shown and never counts, since a wish is not an expected answer. This is a lower bar than truth: the tool cannot tell whether a recording is real, or whether the test compares with the answer it asked for.

## The look

On a terminal every answer is drawn in the purple neon of phactory, and ph's shader lights it. Into a pipe or a file, with `--json`, with `NO_COLOR` or with `TERM=dumb` it is plain text. `make look` shows every screen.

## Commands

Every command but `print` begins with one line that counts the intents: how many are proved by something outside, only by the agent's own answers, and by nothing. Every command takes `--json`, before or after its name, and then prints one object as in `schema.json`.

| Command | What it does |
|---|---|
| `intents` | Print the counts: intents by who proved them, tests by kind of claim and by whether something is behind it. |
| `intents check` | Print every mistake as `path:line: kind: message`. |
| `intents list [ID...] [--unproved] [--own] [--changed]` | List intents: all, the ones named, the ones no test proves, the ones only the agent's own answers prove, the ones whose text changed since somebody looked at their proof. |
| `intents tests [NAME...] [--unlinked] [--unbacked]` | List tests with their claim and their intents: all, the ones named, the ones no intent names, the ones whose claim has nothing behind it. |
| `intents commits REV [--none]` | Say which intents a commit (`HEAD`) or a range (`main..topic`) belongs to. `--none` keeps those that belong to none. |
| `intents finding TEXT` | Suggest up to five intents a finding may belong to, best first, or say none. |
| `intents add --section HEADING --what TEXT --how TEXT [--proof TEXT]` | Add an intent at the end of the section's table and print its id. The proof is `None.` if you give none. |
| `intents looked ID...` | Note that somebody looked at the proof of these intents as their text is now. |
| `intents prove ID...` or `--all` | Run the tests of these intents, each once, and keep when each last passed. |
| `intents load SOURCE` | Read a page whose tables have no ids, give each row one, and write it to `page`. An existing other file is not overwritten. |
| `intents print [--plain]` | Print the page from what was read. `--plain` leaves out the ids. |

Only `add`, `load`, `looked` and `prove` write a file, and one that fails changes nothing, but for the tests that had passed before `prove` was stopped.

It exits with 0 when all is well, 1 when `check` finds a mistake or `prove` has a test that fails or an intent without one, and 2 when the command cannot be carried out, with one line on stderr that says why. Listing something is not a failure.

### Details

**Tables.** A table of intents has the heads `Id`, any text, `How`, `Proof`. A table whose last two heads are `How` and `Proof` and which is not one is a `bad-row` at its head line. Every other table is text, and so is everything in a code fence. Every row with four cells is an intent, also with a double or bad id. A row with another number of cells is only a `bad-row` and is not counted. The section is the nearest heading above. JSON gives a cell with `\|` as `|`, and `add` takes it that way too.

**Ids.** A new id takes the word of the last id in its table, or else the first word of the nearest heading above, in lower case, skipping a, an and the, or `intent` if there is no word of the letters a to z. Its number is one above the highest that word ever had, in the page and in its git history.

**Tests in a proof.** A code span names a test when it is the name or the path of one. It is an `unknown-test` when it is none and is made of small letters, then digits, then small letters or digits (`d12`, `f2c`), or is a path that begins with the fixed part of `tests`. Any other code span is prose, so a mistyped name without a digit goes unseen. A range takes the names between its ends in plain text order. An end that does not exist, or a last before the first, is an `unknown-test`.

**Claims.** The claim is the first line of the test that starts with `ref:` after spaces and comment marks. A line that starts with `#` or `//` is a comment, and what is there is no step. A program is backed when its marker from `[programs]` is in a step, so choose the text of a call and not the bare name. An empty marker is an error. A recording is backed when PATH is a file and its file name is in a step. A specification is backed by an `http` address and some text after it. `ref: NAME` alone means `program NAME` when `[programs]` has it. A line that begins with "the owner" is the claim `owner`. Anything else is `unclear`.

**Findings.** A word is a run of four or more letters, in lower case; a digit, an underscore or an apostrophe ends it. It is not one of: that this with from your have what when which where then them they into once after before without nothing. A candidate shares at least two different words with the text and the how of an intent. Its score is the sum of 1/n over those words, n being the number of intents that have the word. Ties go in page order. These are suggestions, not answers.

**Filters** together mean "and". An id or a test name that does not exist is an error (exit 2). `looked` and `prove` with no id are errors too.

**Running.** `run` is a shell command, started in the folder of `intents.toml`, with `{name}` and `{path}` quoted. What it prints goes to stderr. An intent without a test does not stop the others from running. A test that fails keeps the time it last passed. Times are in UTC, to the second.

### Mistakes

`double-id`, `bad-id` (missing, or not a word and a number like `tabs-4`), `missing-field` (an empty text, how or proof), `unknown-test` (a proof that names a test that does not exist), `bad-row` (the wrong number of cells, or a row that would not print back as it was), `double-test` (two files with one name). A double is reported at each row or file after the first. There is one `missing-field` for each empty cell and one `unknown-test` for each name. A `double-test` is at line 1 of the later path, and the first path is used. Mistakes are sorted by path, then line. Paths are seen from the folder of `intents.toml`. An intent that nothing proves is not a mistake.

### Commits

A commit belongs to the intents it names in its message, in a line `Intent: tabs-1, tabs-4`, and to the ones whose tests it changes. The two are shown apart, since one test can prove many intents. A named id that is not in the page is shown as unknown. An intent whose row is added by a commit that also changes a file other than the page, the state and the tests is shown as added with its code. `intents.toml` does not count as code. This holds also for a row that is not in the page now, as when `main..topic` is asked from main.

Commits are compared with the page as it is now, and a merge with its first parent. Adding, deleting or renaming a test is a change to it. `--none` keeps a commit that names no known id and changes no linked test. Commits come in the order of `git log`, merges too, with the whole sha. The line must begin with `Intent:`; the ids are separated by commas or spaces, and there may be several such lines.

### What is kept

`intents-state.json` lies beside `intents.toml` and belongs in git. An intent is `never` looked at, `current` or `changed`. Only its text and its how count, to the letter. A test that passes does not mark an intent as looked at. `--changed` lists only `changed` and not `never`. What is kept about an intent or a test that is gone is dropped at the next write. A state file that cannot be read is an error, and is never overwritten.

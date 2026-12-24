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

**A claim is only counted when a script finds something behind it**: a step that asks the program, the recorded file, an address and a section, a date and a quote. Otherwise the answer is the agent's own. This is a lower bar than truth. The tool cannot tell whether a quote is real, or whether the test compares with the answer it asked for.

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
| `intents add --section HEADING --what TEXT --how TEXT [--proof TEXT] [--word WORD]` | Add an intent at the end of the section's table and print its id. The proof is `None.` if you give none. |
| `intents looked ID...` or `--all` | Note that somebody looked at the proof of these intents as their text is now. |
| `intents prove ID...` or `--all` | Run the tests of these intents, each once, and keep when each last passed. |
| `intents load SOURCE` | Read a page whose tables have no ids, give each row one, and write it to `page`. An existing other file is not overwritten. |
| `intents print [--plain]` | Print the page from what was read. `--plain` leaves out the ids. |

It exits with 0 when all is well, 1 when `check` finds a mistake or `prove` has a test that fails or an intent without one, and 2 when the command cannot be carried out, with one line on stderr that says why. Listing something is not a failure.

### Mistakes

`double-id`, `bad-id` (missing, or not a word and a number like `tabs-4`), `missing-field` (an empty text, how or proof), `unknown-test` (a proof that names a test that does not exist), `bad-row` (the wrong number of cells, or a row that would not print back as it was), `double-test` (two files with one name). A double is reported at each row or file after the first. An intent that nothing proves is not a mistake.

### Commits

A commit belongs to the intents it names in its message, in a line `Intent: tabs-1, tabs-4`, and to the ones whose tests it changes. The two are shown apart, since one test can prove many intents. A named id that is not in the page is shown as unknown. An intent whose row is added by a commit that also changes a file other than the page, the state and the tests is shown as added with its code.

### What is kept

`intents-state.json` lies beside `intents.toml` and belongs in git. An intent is `never` looked at, `current` or `changed`. Only its text and its how count, to the letter.

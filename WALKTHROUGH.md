# Walkthrough

Try the steps in order, in one shell. Each builds on the ones before it. The commands take less than half a minute in all. The rest is reading.

## What it is

`intents` keeps what a project is supposed to do as data, in a Markdown page a person can read. Each intent has an id, the why, how it is used and the tests that prove it. The tool finds broken links, and above all it says who wrote each expected answer: something outside the project, or the agent that built the feature. It is for you and for the agents that work for you. It is checked against OpenFastTrace, Doorstop, git, the shell, the JSON Schema specification and a frozen copy of phactory's features page.

## How it is built

![The parts of intents: the page, the tests, git and intents.toml go into the tool, which prints an answer and writes the page and intents-state.json](docs/walkthrough/architecture.svg)

- **It reads** the page, the tests, `intents.toml` (where they are and how to run one) and, for commits and new ids, git.
- **`page.py`** reads the tables. **`tests.py`** reads what each test claims, in a line such as `# ref: program bc`, and looks for something behind the claim. **`git.py`** asks git. **`config.py`** reads `intents.toml` and keeps the state. **`cli.py`** has the commands. **`look.py`** draws the answer.
- **State** is two files in your project, both for git: the page, and `intents-state.json` with when somebody last looked and when each test last passed.
- **Not there on purpose:** no server, no database, no cache, no library. Every command reads everything again.

## Set up

You need git, `make`, `uv`, Python 3.11 or later, and Java 17 for the checks. All are on this Mac.

```sh
git clone git@github.com:axsaucedo/intent-log.git
cd intent-log
```

A few seconds. The next one takes about five seconds, also when nothing is in uv's cache yet (37 MB). It puts the tool and the references for the checks into `.venv` and `tmp` in this folder and nothing outside it but uv's cache.

```sh
make setup
```

This one takes a second. It makes two small projects to play with, `tmp/till` and `tmp/phactory`, and lets this one shell find `intents`. Run it again to start afresh.

```sh
sh docs/walkthrough/demo.sh
export PATH="$PWD/.venv/bin:$PATH"
```

## Feature tour

Three words come back in every answer. They say who wrote the expected answer of an intent's tests:

- **outside:** at least one test asks a real program, or uses a recording, a specification or the like, and the tool finds that in the test.
- **own:** there are tests, but the agent wrote all their answers, or a test claims more than the tool can find in it.
- **nothing:** no test proves it.

### 1. See every screen

Every command of the tool, one after the other, on a small made-up project. This is the one to judge by eye.

```sh
make look
```

![The help and the first answers of the tool in purple neon on a very dark ground](docs/walkthrough/01-look.svg)

*`make look`, the first 48 rows, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** a purple tile with the count, a bar that fills once and settles, purple ids, blue code, and calm space between things.

**Broken:** plain white text, a bar that jumps or leaves a rest behind, or a cursor that is gone at the end.

### 2. Load phactory's page

The frozen page of 24 December has no ids. Loading gives each row one and changes nothing else. Then ask who proves it all.

```sh
cd tmp/phactory
intents load adrs/features.md
intents
```

![161 intents: 2 outside, 156 own, 3 nothing, with a bar that is pink nearly from end to end](docs/walkthrough/02-phactory.svg)

*`intents load, then intents`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** `161 intents`, `2 outside  156 own  3 nothing`. Of 22 tests that claim a program, 1 has something behind it.

**Broken:** other numbers, or an error about a row.

### 3. See through a claim

Both tests say that their answer comes from tmux. Only one of them asks tmux. The sign is the word `tmuxcopy` in a step, as `intents.toml` of this project says.

```sh
intents tests c02 d02
```

![Two tests that claim a program; c02 counts as outside, d02 counts as own](docs/walkthrough/03-claims.svg)

*`intents tests c02 d02`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** `c02` counts as outside, `d02` as own, each with the reason beside it.

**Broken:** both have the same verdict.

### 4. Find what nothing proves

These are only hoped for.

```sh
intents list --unproved
```

![Three intents of phactory that no test proves](docs/walkthrough/04-unproved.svg)

*`intents list --unproved`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** three intents, `start-13`, `start-15` and `speed-1`, each proved by nothing.

**Broken:** an intent in the list that has a test beside "proved by".

### 5. Find tests that prove no intent

A test nobody names is either forgotten or not needed.

```sh
intents tests --unlinked
```

![Three workflows that no intent names: d29, m05 and u09](docs/walkthrough/05-unlinked.svg)

*`intents tests --unlinked`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** `d29`, `m05` and `u09`, each with no intents.

**Broken:** a test in the list that has an intent.

### 6. Read a small project

The till is made up: it adds prices, prints a receipt and gives change. One test asks the real `bc`, one compares with a recorded receipt, one claims `bc` and does not ask it.

```sh
cd ../till
intents list
```

![The four intents of the till with how, proof, who proved them and when](docs/walkthrough/06-list.svg)

*`intents list`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** four intents. `adding-1` and `adding-2` are outside, `paying-2` is own, `paying-1` is nothing.

**Broken:** `paying-2` counts as outside. It would mean that a claim is believed without a reason.

### 7. Prove it

Run the tests of every intent, each once. A mark turns beside the one that runs; `t01` takes a second so that you can see it.

```sh
intents prove --all
```

![Four tests passed and one intent has no test](docs/walkthrough/07-prove.svg)

*`intents prove --all`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** four tests `passed`, and `paying-1` with `no test`. The exit is 1 because of that one.

**Broken:** the mark still turns at the end, or a time is missing.

### 8. Break something and prove it again

Turn the change round, prove the one intent, and put it back.

```sh
sed -i '' 's/$1 - $2/$2 - $1/' till.sh
intents prove paying-2
intents list paying-2
git checkout -q till.sh
```

![The test t02 failed, and the list still has the time when it last passed](docs/walkthrough/08-broken.svg)

*`intents prove paying-2, then intents list paying-2`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** `t02` failed in red, and `last passed` still has the time from step 7.

**Broken:** `passed`, or the time is gone.

### 9. See what changed since you looked

You note that you looked at the proof of two intents. Then the text of one changes.

```sh
intents looked adding-1 adding-2
sed -i '' 's/the total, for/the total and the date, for/' intents.md
intents list --changed
```

![adding-2 is marked as changed since somebody looked at its proof](docs/walkthrough/09-changed.svg)

*`intents looked, then intents list --changed`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** only `adding-2`, with an amber `changed`. Its test still passes, and that says nothing about the date.

**Broken:** an empty list, or `adding-1` in it.

### 10. Add an intent with a mistake, and find it

The proof names a test that does not exist.

```sh
intents add --section Paying --what 'Split a bill, for a table of friends.' --how 'not built' --proof '`t09`'
intents check
```

![The new id paying-3, then a red line: unknown-test, there is no test t09](docs/walkthrough/10-check.svg)

*`intents add, then intents check`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** the new id is `paying-3`, and `check` gives `intents.md:16`, `unknown-test`, `t09`. The exit is 1.

**Broken:** no mistake, or another line than the one of the new row.

### 11. Ask whose commit it was

The till has five commits. The message can name an intent, and a changed test links to one.

```sh
intents commits HEAD~4..HEAD
```

![Four commits with the intents they name, the ones they link to, an unknown id and one added with its code](docs/walkthrough/11-commits.svg)

*`intents commits HEAD~4..HEAD`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** "give change" names `paying-2`, has `paying-9` as unknown, and was added with its code. "what the prices are in" has nothing below it.

**Broken:** `paying-9` stands as named, or a commit is missing.

### 12. Find work that belongs to no intent

The question a reviewer asks.

```sh
intents commits HEAD~4..HEAD --none
```

![The one commit that belongs to no intent](docs/walkthrough/12-none.svg)

*`intents commits HEAD~4..HEAD --none`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** one commit, "docs: say what the prices are in".

**Broken:** more than one.

### 13. Ask where a finding belongs

The tool suggests by the words two texts share. When it has nothing, it says so.

```sh
intents finding 'a customer gets the wrong change after paying with a note'
intents finding 'the printer is out of paper'
```

![A candidate for the first finding, and the word none for the second](docs/walkthrough/13-finding.svg)

*`intents finding, twice`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** `paying-2` with the words `change note`, then `none`.

**Broken:** a candidate for the printer.

### 14. Read the page itself

On a terminal the page has colours and keeps every character.

```sh
intents print
```

![The page of the till as Markdown, with neon headings and ids](docs/walkthrough/14-print.svg)

*`intents print`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** the Markdown as it is in the file, with purple headings and ids.

**Broken:** a character that is not in `intents.md`.

### 15. Give it to an agent or a pipe

With `--json`, or into a pipe, there is no colour and no drawing.

```sh
intents list paying-2 --json
intents | cat
```

![One JSON object, then the counts as plain text](docs/walkthrough/15-plain.svg)

*`intents list paying-2 --json, then intents | cat`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** one JSON object, then plain lines that begin with `5 intents:`.

**Broken:** a purple tile or odd signs such as `[38;2`.

### 16. Let the tool judge itself

This project keeps its own intents.

```sh
cd ../..
intents
intents list --own
```

![The counts of this project and the intents that only its own answers prove](docs/walkthrough/16-itself.svg)

*`intents, then intents list --own`, 100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** `13 intents`, 10 outside, 3 own, 0 nothing, and then the three.

**Broken:** the numbers of the two answers differ.

## Try it on your own things

It has never been tried on a live project of yours, only on the frozen copy of phactory's page. Start with a copy of one page:

1. Make an empty folder, copy a page with a table into it as `old.md`, and copy its test files into a folder `tests` in it. The table needs three columns, and the last two heads must be `How` and `Proof`.
2. Write an `intents.toml` there. The last two lines are only an example: name the programs your tests really ask, and the text that marks such a step.

   ```toml
   page = "intents.md"
   tests = "tests/*"

   [programs]
   tmux = "tmuxcopy"
   ```

3. Run `intents load old.md`, then `intents`. It writes a new `intents.md` and leaves `old.md` as it is. `0 tests` means that the `tests` line matches no file. A program you do not name under `[programs]` never counts as outside.

**What it reads:** `intents.toml`, the page, the tests, and git's history if the folder is in a repository. **What it writes:** only `add` and `load` write the page, and only `looked` and `prove` write `intents-state.json`. `prove` needs one more line in `intents.toml`, such as `run = "sh {path}"`, and runs your tests with it, so whatever they do is done. **To undo:** delete the folder. Your own page and tests are not touched, since you work on copies.

Giving phactory's real page its ids changes nearly every line of its tables once, so do it when no other branch touches that page.

## What is not there

- **"Outside" is a lower bar than truth.** The tool sees that a test asks a real program or opens a recording. It does not see whether the test compares with the answer.
- **Findings match by shared words only.** "Loading" does not find "load". Expect it to miss things.
- **A mistyped test name without a digit goes unseen.** It reads as ordinary text.
- **How much one intent covers** is copied from the rows of phactory's page. Whether that suits other projects, only use will show.
- **Only you can judge the look.** Nobody has seen it in ph, whose shader adds a glow to the screen. These pictures do not have it.
- There is no page in a browser, no editor and no watching of files.

## If something looks wrong

`make test` runs all the checks, in two to four minutes. `make test NAME=c12` runs one. They are in `tests/checks/`, and the ones written by somebody who never saw the code are in `holdout/`. Read `README.md` first: its "Details" say exactly what each command promises. To run this tour again and draw every picture anew, start from a fresh clone and run `make setup`, then `python3 docs/walkthrough/render.py`.

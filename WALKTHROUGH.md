# Walkthrough

Try the steps in order, in one shell. Each builds on the ones before it. The commands take less than half a minute in all. The rest is reading.

## What it is

`intents` keeps what a project is supposed to do as data, in a Markdown page a person can read. Each intent has an id, the why, how it is used and the tests that prove it. The tool finds broken links, and above all it says who wrote each expected answer: something outside the project, or the agent that built the feature. It is for you and for the agents that work for you. It is checked against OpenFastTrace, Doorstop, git, the shell, the JSON Schema specification and a frozen copy of phactory's features page.

## How it is built

![The parts of intents: the page, the tests, git and intents.toml go into the tool, which prints an answer and writes the page and intents-state.json](docs/walkthrough/architecture.svg)

- **It reads** the page, the tests, `intents.toml` (where they are and how to run one) and, for commits and new ids, git.
- **`page.py`** reads the tables. **`tests.py`** reads what each test claims in its `ref:` line and looks for something behind the claim. **`git.py`** asks git. **`cli.py`** has the commands. **`look.py`** draws the answer.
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

### 1. See every screen

Every command of the tool, one after the other, on a small made-up project. This is the one to judge by eye.

```sh
make look
```

![The help and the first answers of the tool in purple neon on a very dark ground](docs/walkthrough/01-look.svg)

*`make look`, plain white text, a bar that jumps or leaves a rest behind, or a cursor that is gone at the end.100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** the first 48 rows, 

**Broken:** a purple tile with the count, a bar that fills once and settles, purple ids, blue code, and calm space between things.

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

Both tests say that their answer comes from tmux. Only one of them asks tmux.

```sh
intents tests c02 d02
```

![Two tests that claim a program; c02 counts as outside, d02 counts as own](docs/walkthrough/03-claims.svg)

*`intents tests c02 d02`, both have the same verdict.100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** 

**Broken:** `c02` counts as outside, `d02` as own, each with the reason beside it.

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

*`intents tests --unlinked`, a test in the list that has an intent.100 columns. A drawing of the program's real output, not a photograph of a window, and without ph's shader.*

**Right:** 

**Broken:** `d29`, `m05` and `u09`, each with no intents.

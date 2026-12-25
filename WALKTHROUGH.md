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

<h1 align="center"><img src="docs/banner.png" alt="intent-check: do code and promises agree" width="820"></h1>

**A coding agent writes down what your project promises, and a fresh one checks whether the code, the documents and the tests keep it.**

![A small notes program has five promises and four passing tests. After /intent-check, a report lists five problems, each with the side that is wrong and how sure the agent is.](docs/film.gif)

*A replay of a real run on [`demo/`](demo), faster than it was. The texts are the agent's own. Claude Code looks different on your screen.*

It is two skills for coding agents. We made and tried them in Claude Code. They also install in Copilot CLI, Codex and others, where we have not run them yet. There is no program, and the only thing to maintain is one page.

- **`intent-infer`** reads your project and writes `INTENT.md`, one page of numbered promises. You correct it, and then it is the truth.
- **`intent-check`** compares the project with that page. It reports broken promises, behaviour that nobody asked for, wrong documents, and **tests that would not notice if a promise broke**.

## Try it in two minutes

The demo is a notes program of 67 lines with faults in it. See them by hand first, without an agent. It needs only git and Python 3.9 or later:

```sh
git clone https://github.com/axsaucedo/intent-check
cd intent-check/demo
cat INTENT.md                       # the five promises
python3 -m unittest                 # and all four tests pass
python3 jot.py add buy milk
python3 jot.py add call the bank
python3 jot.py list --oldest        # demo/README.md says: the oldest first. Nothing changes
python3 jot.py delete 1             # promised: it asks first. It does not
python3 jot.py export jot.json      # promised: a failed command leaves the notes. It wipes them: jot.json is their file
rm jot.json                         # so that the program starts afresh
```

This film is drawn from their real output, by [`docs/film.py`](docs/film.py):

![In a terminal, the five promises of the notes program are shown and its four tests pass. Then list --oldest shows the newest note first, delete removes a note without asking, and an export onto the notes file leaves it with 0 bytes.](docs/demo.svg)

Then let the skill find them. That needs [Claude Code](https://code.claude.com/docs). Nothing is installed:

```sh
claude --plugin-dir ../plugins/intent-check "/intent-check"
```

This starts an agent, which takes about a minute and counts against your plan. We planted three faults: `delete` never asks, `list --oldest` does nothing, and the test for `export` compares nothing. The agent finds these and two that we had not seen. One is that exporting to the notes file itself wipes all notes. It asks before it runs commands, unless you allow them, and it writes [a report like this one](docs/demo-report.md) to `INTENT-REPORT.md`. Then try `/intent-check break 4`: in about a minute the agent breaks the export in two ways. When a note is missing from the export, no test notices.

## Install

**Claude Code,** 2.1.292 or later:

```sh
claude plugin install intent-check --marketplace axsaucedo/intent-check
```

**Copilot CLI:**

```sh
copilot plugin marketplace add axsaucedo/intent-check
copilot plugin install intent-check@intent-check
```

**Codex:**

```sh
codex plugin marketplace add axsaucedo/intent-check
codex plugin add intent-check@intent-check
```

**Any other agent that reads skills,** into the project you are in, with Node.js. It asks which agents you use:

```sh
npx skills add axsaucedo/intent-check
```

Or copy the two folders in [`plugins/intent-check/skills`](plugins/intent-check/skills) to where your agent looks for skills, for example `~/.claude/skills` or `~/.agents/skills`.

Start a new session afterwards. To update or remove the plugin, use `plugin update` or `plugin uninstall` in Claude Code and Copilot CLI, and `plugin marketplace upgrade` or `plugin remove` in Codex.

## On a real project

[jrpcx](https://github.com/axsaucedo/jrpcx), by the same author, is a small Python library that calls JSON-RPC servers. It has 319 tests, and all of them pass.

`intent-infer` took 3 minutes and wrote [this page](example/INTENT.md). Two of its 25 promises:

> 8\. **A user can limit how long a call may take.** `timeout` on the client applies to all its requests, and `timeout` on a single `call` replaces it for that call. [...]
>
> 17\. **A result can be turned into the user's own type.** `result_type=` on `call` accepts a dataclass, a Pydantic model or any function that takes the raw result. [...]

`intent-check` took 5 minutes and wrote [this report](example/INTENT-REPORT.md). Of its ten main problems, shortened:

> **4. Timeouts that the user sets are ignored, and without one a call can hang forever.** `call(..., timeout=...)` is accepted and never used, in both clients. [...] **Wrong side:** `code`
>
> **5. A dataclass given as `result_type` gets the whole result in its first field, and a Pydantic model refuses it.** [...] **Wrong side:** `code`. `test_result_type_with_dataclass` hides this by passing `lambda d: User(**d)`
>
> **8. No test would notice if headers, login details, timeouts or network errors stopped working.** [...] **Wrong side:** `test`
>
> **10. Several README examples fail or find nothing when copied.** `client.call("tools/call", name=..., arguments=...)` raises `TypeError`, already in the Quick Start [...] **Wrong side:** `document`. For named arguments to `call` `not decided` [...]

Each problem also says how sure the agent is: `seen` if it ran it and saw it, `read` if it follows from the code. These were all `read`. [A script](example/try.py), which needs [uv](https://docs.astral.sh/uv/), tries the eight that are about the library and not about its tests, and all eight are real:

```
4. timeout=0.5 on a call that takes 2 s
    'done', after 2.0 s
10. The first call of the README
    TypeError: JSONRPCClient.call() got an unexpected keyword argument 'name', after 0.0 s
```

In real use you would correct the page before the check. Here nobody did, so both files are as the agent wrote them, for jrpcx at commit `a0f31af`. The skill has since learned to put the date and the commit on top of a report.

## Use

In the project, in a session of your agent:

1. `/intent-infer` writes `INTENT.md`. If you have such a page already, also under another name, it leaves it alone and tells you what it would add.
2. **Read the page, correct it and commit it.** It says what the agent thinks is meant. Where the program does something else, that stands under the promises, and then come questions for you.
3. `/intent-check` writes `INTENT-REPORT.md` and changes nothing else. The next check writes over it, so commit it if you want to keep it.
4. Decide for each problem what is wrong: the code, the page, a document or a test.

`/intent-check 3 8` checks only these promises. `/intent-check break 8` also proves the tests: the agent breaks promise 8 in a copy, in two ways, and sees whether a test fails. Without a number it takes five promises. A check of some promises writes `INTENT-REPORT-PART.md` and leaves the whole report alone. In Codex a skill starts with `$`, as in `$intent-check`.

Claude Code starts a fresh agent for the check by itself. In other agents, start a new session for it, so that the one who built the project does not judge it.

## What it costs

| | Time | List price on Claude Opus |
|---|---|---|
| `intent-check` on the demo | 1 minute | $0.30 |
| `intent-infer` | 3 to 15 minutes | $1.50 to $3.00 |
| `intent-check` | 5 to 39 minutes | $1.80 to $5.70 |
| `intent-check break` for three promises | 17 minutes | $2.30 |

Measured on two projects of a few thousand lines of code each, on a busy laptop. The longest times are from the one that the agent had to build first, at low priority. A larger project takes longer. On a subscription it counts against your limits.

## What it cannot do

- **It does not find everything,** and two runs do not find quite the same. It is a review and not a proof, and not a gate for merges.
- **It cannot know what you want.** That is why you correct the page.
- **It is an agent that judges.** Trust `seen` more than `read`, and ask for `break` where it matters.
- **It runs your project's tests and program.** The skills tell the agent to stay away from real accounts and to work in a copy, but that is an instruction and not a sandbox. Do not use it on code that you would not run yourself.
- **It is little tried.** We ran these skills with Claude Opus on the demo and on two projects with good documents and many tests. In Copilot CLI and Codex we only tried the installation. Nobody has used it over months.

## How it is checked

There are two kinds of check, and only the first runs by itself.

```sh
make test     # needs Python 3.9 and git
make check    # needs Claude Code. No agent starts
make test-all # both of them, with one count: before a merge, with make lint, which needs ruff
```

`make test` takes a second and makes 20 checks: the plugin files parse and agree with the skills, every link between the pages leads to a file, the four tests of the demo pass, and four faults of the demo are still in it: the three that we planted and the export that wipes the notes. The last one runs the other 19 on a copy with a mistake for each of them but one, and each has to be red there. The first 19 passed on 29 December 2026, and `make check` passed with Claude Code 2.1.358.

**Neither of them runs a skill.** Whether the instructions work is tried by hand with an agent, and [docs/evidence.md](docs/evidence.md) has every trial. All of them are from December 2026, with Claude Opus 5.6:

- On a project with ten planted faults, four runs of `intent-check` found all ten each time. We planted the faults ourselves, and ten faults in one project are few.
- Where two checks said that the tests would notice a broken promise, an agent that did not know this broke 14 promises, and the tests noticed all 14.
- We tried 13 reported problems on two projects that had no planted faults, and all 13 are real.

More: [a guide](docs/guide.md) to the idea and to working with it, [why it is built this way](adrs/README.md) and [how to contribute](CONTRIBUTING.md).

## Licence

[Apache-2.0](LICENSE). [NOTICE](NOTICE) says what comes from where.

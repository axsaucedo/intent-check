# intent-check

Two skills for coding agents that keep a project true to what it is meant to do.

- **`intent-infer`** reads a project and writes `INTENT.md`: one page of numbered promises, what a user can rely on. You correct it, and then it is the truth.
- **`intent-check`** starts a fresh agent that compares the project with that page. It reports the promises that do not hold, behaviour that nobody asked for, documents that are wrong, and **tests that would not notice if a promise broke**.

There is no program to run and nothing to maintain but your page.

## An example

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

In real use you would correct the page before the check. Here nobody did, so both files are as the agent wrote them.

## Install

**Claude Code,** 2.1.292 or later:

```sh
claude plugin install intent-check --marketplace axsaucedo/intent-log
```

**Copilot CLI:**

```sh
copilot plugin marketplace add axsaucedo/intent-log
copilot plugin install intent-check@intent-check
```

**Codex:**

```sh
codex plugin marketplace add axsaucedo/intent-log
codex plugin add intent-check@intent-check
```

**Any other agent that reads skills,** into the project you are in, with Node.js. It asks which agents you use:

```sh
npx skills add axsaucedo/intent-log
```

Or copy the two folders in [`plugins/intent-check/skills`](plugins/intent-check/skills) to where your agent looks for skills, for example `~/.claude/skills` or `~/.agents/skills`.

Start a new session afterwards. To update or remove the plugin, use `plugin update` or `plugin uninstall` in Claude Code and Copilot CLI, and `plugin marketplace upgrade` or `plugin remove` in Codex.

## Use

In the project, in a session of your agent:

1. `/intent-infer` writes `INTENT.md`. If you have such a page already, also under another name, it leaves it alone and tells you what it would add.
2. **Read the page, correct it and commit it.** It describes what the project does today, mistakes included. It ends with what disagrees and with questions for you.
3. `/intent-check` writes `INTENT-REPORT.md` and changes nothing else. The next check writes over it, so commit it if you want to keep it.
4. Decide for each problem what is wrong: the code, the page, a document or a test.

`/intent-check 3 8` checks only these promises. `/intent-check break 8` also proves the tests: the agent breaks promise 8 in a copy, in two ways, and sees whether a test fails. Without a number it takes five promises. A check of some promises writes `INTENT-REPORT-PART.md` and leaves the whole report alone. In Codex a skill starts with `$`, as in `$intent-check`.

Claude Code starts a fresh agent for the check by itself. In other agents, start a new session for it, so that the one who built the project does not judge it.

## What it costs

| | Time | List price on Claude Opus |
|---|---|---|
| `intent-infer` | 3 to 7 minutes | $1.50 to $2.80 |
| `intent-check` | 5 to 10 minutes | $1.80 to $2.90 |
| `intent-check break` for three promises | 17 minutes | $2.30 |

Measured on two projects of 2,100 and 4,900 lines of code. A larger one takes longer. On a subscription it counts against your limits.

## What it cannot do

- **It does not find everything,** and two runs do not find quite the same. It is a review and not a proof, and not a gate for merges.
- **It cannot know what you want.** That is why you correct the page.
- **It is an agent that judges.** Trust `seen` more than `read`, and ask for `break` where it matters.
- **It runs your project's tests and program.** The skills tell the agent to stay away from real accounts and to work in a copy, but that is an instruction and not a sandbox. Do not use it on code that you would not run yourself.
- **It is little tried.** We ran the skills with Claude Opus on two projects with good documents and many tests. In Copilot CLI and Codex we only tried the installation. Nobody has used it over months.

More: [how it was tried](docs/evidence.md) and [why it is built this way](docs/design.md).

## Licence

[MIT](LICENSE)

# Architecture

These files are the architecture as it is now, one per area, and the single source of truth. Read them first. A change that alters a decision edits its file in the same change, and git has the history. Where a file and the code disagree, the code wins and the file is fixed.

intent-check is two skills for coding agents: one writes down what a project promises, and one lets a fresh agent check the project and its tests against that page. Everything else in the repository explains, shows or checks them.

| File | Covers |
|---|---|
| [skills.md](skills.md) | The two skills and the plugin: what they are, what the page and the report are, and what the agent may and may not do |
| [checks.md](checks.md) | The demo, the example, and what can be checked without an agent |

## What runs

Nothing of ours. The user's coding agent reads a skill and follows it. There is no process, no server, no configuration and no stored state. The skills leave two files in the user's project: `INTENT.md` and `INTENT-REPORT.md`.

## How to run it

`make` lists all commands. The ones to know:

```sh
make test     # the plugin files, the links and the demo, without an agent
make check    # Claude Code validates the plugin. No agent starts
make run      # the check on the demo, in Claude Code. It starts an agent and costs
make film     # draw docs/demo.svg again
```

`make test` needs Python 3.9 and git. `make check` and `make run` need Claude Code.

## Where things are

| Folder | What is in it |
|---|---|
| `plugins/intent-check/` | the plugin: its file, and the two skills in `skills/` |
| `.claude-plugin/` | the marketplace file that lists the plugin |
| `demo/` | a notes program of 67 lines with faults that we know |
| `example/` | a page and a report on a public library, and a script that tries the report |
| `docs/` | the guide, the trials, the films and the script that draws one of them |
| `check.py` | what `make test` runs |

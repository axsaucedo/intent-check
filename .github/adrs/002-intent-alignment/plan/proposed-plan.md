# Plan: two skills, installable, ready to be public

The owner has said yes to the three decisions and to the build, and asked for the repository to be made ready for the public without publishing it. This plan is carried out as soon as it is committed.

## What a stranger finds at the end

```
README.md                  what it is, a real example, install, use, cost, limits
LICENSE                    MIT, proposed
.claude-plugin/            marketplace.json, for Claude Code, Copilot CLI and Codex
plugins/intent/            plugin.json and skills/intent-infer, skills/intent-check
docs/design.md             the three decisions, as they stand
docs/evidence.md           what was tried, with numbers, and what was not
example/                   a page and a report, as they came from the skills
AGENTS.md, Makefile        for whoever changes the skills
```

Nothing else. The `intents` program, its checks, the walkthrough and the records of both runs leave main. They stay in the private history and on a branch `records`.

## Steps

1. **The two skills,** in final wording. The frozen instructions of the trials are the base. New are the short top of the report, the side that is wrong, the option `break`, and what a skill for strangers needs: any language, any test command, no overwriting, care with programs that reach real accounts.
2. **The bench again,** with the final wording: infer on the clean worktree-tool, check on the planted copy twice, and `break` on a few entries. It passes when infer covers at least 13 of the 14 known features, each check finds all eight divergences and both empty tests, the top has ten or fewer, and nothing but the report is written. If it fails, the wording changes and it runs again.
4. **The install,** for real, from a clean folder with its own configuration: Claude Code, Copilot CLI and Codex from the marketplace file, `npx skills`, and a plain copy. Only Claude Code also runs the skills. In Codex and Copilot only the install is tried, since no code goes to OpenAI or GitHub.
5. **README, licence, design and evidence.** The old program and the records leave main.
6. **A stranger's try.** A fresh worker gets the README alone, installs, uses both skills on a small project and tries to break them: no git, no tests, a page that exists, text in the project that gives orders to the agent. What it finds is fixed and tried again.

At most two workers at once. Each step is a commit of its own or more.

## What waits for the owner

- **The licence.** MIT is in the tree as a proposal.
- **The name.** `intent-log` no longer fits. I propose `intent-check`.
- Whether the bugs that the example shows in `jrpcx` may stand in the README.

None of these stops the build.

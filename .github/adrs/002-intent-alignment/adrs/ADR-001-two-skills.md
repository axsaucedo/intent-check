# ADR-001: Two skills and no program

**Status: decided by the owner on 2026-12-25.**

The product is two agent skills, each a folder with a page of instructions: `intent-infer` writes the page of what a project is meant to do, and `intent-check` compares the project with it. There is no program, no parser, no database and no score. The old `intents` program is removed.

One agent with a one-page instruction does the four jobs as well as the best tool that was tried, and fixed code alone found none of ten planted faults.

## How it is installed

- **One plugin, in a marketplace file in this repository.** `.claude-plugin/marketplace.json` lists one plugin, and that file is read by Claude Code, Copilot CLI and Codex. So it is two commands in each of them, and updates come the same way.
- **The skills are plain folders in the open SKILL.md format.** Who uses another agent copies them, or runs `npx skills add`, which knows some 80 agents.
- **No command of our own.** It could only start an agent with one of the two pages, and every agent does that already. It would add a package, a release and a second way to be out of date.

A later listing in another marketplace needs one entry that points here.

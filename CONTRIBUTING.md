# Contributing

Thank you for looking. The product is two pages of instructions, in `plugins/intent-check/skills`, so most changes are a few words.

- **Found something the check missed, or a false alarm?** Open an issue with the promise, what the report said, and what is true. A small public project that shows it helps most.
- **Changing a skill:** run it on `demo/` before and after, and on a project whose faults you know. The demo is broken on purpose, and nothing in its folder says so, since the agent would read it. Say in the pull request what you ran and what came out. A change of wording that nobody ran is a guess.
- **Please leave out** programs, scores, and anything for one language or one test tool. [Why](adrs/skills.md).
- `make test` checks the files, the links and the demo without an agent, and `make check` lets Claude Code validate the plugin. Raise `version` in `plugins/intent-check/.claude-plugin/plugin.json` when a skill changes.

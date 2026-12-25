# Learnings: build

- 2026-12-25: One marketplace file is enough. Claude Code 2.1.358, Copilot CLI 1.0.130 and Codex 0.180.0 each install the plugin from `.claude-plugin/marketplace.json`, tried from a clean home folder. `npx skills add` finds the skills by itself.
- 2026-12-25: None of the three takes a `file://` address, so an install is tried from a folder or from GitHub.
- 2026-12-25: The final wording finds all ten planted faults in both runs, in 10 and 7 minutes, and both put them on top with ten problems. The frozen instruction gave 20 and 21 in one list.
- 2026-12-25: The example had to be a public project. `jrpcx` gave a better one than worktree-tool would have: the first example of its README fails, and its 319 tests pass.
- 2026-12-25: A skill of a plugin that sits outside the folder of a sandboxed session cannot read its own references. The bench has to load a copy from its tools folder.

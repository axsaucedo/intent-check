# Holdout learnings

- 2026-12-24. Nine holdout checks met the finished tool for the first time. Eight passed. `h03` failed: an empty marker in `intents.toml` was refused without saying which program has it.
- 2026-12-24. Phase 1 had that right. Phase 2 lost it when the builder was asked to make the tool shorter. 180,000 random inputs had shown that the shorter code gives the same answers, and none of them looked at the text of an error. An aim for a number of lines costs something.
- 2026-12-24. The holdouts were written beside the builder of phase 2 and not before it. Their open questions reached the README late, but none of them turned out to be a fault.

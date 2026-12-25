# Diff specs

Prefix `DIFF`. Design: [diff-design.md](diff-design.md). A check is named by its function in `check/`.

- [x] **DIFF-001**: When `wtt diff WORKTREE` runs, the system shall name the commit where the branch left main (main as STATE-MAIN-001 and STATE-MAIN-002 decide it) and every commit since, newest first, with its subject.
  - Evidence: `src/facts.rs:577-585`; check `diff`
- [x] **DIFF-002**: The system shall list every file on disk that differs from that commit, whether the change is committed, staged, unstaged or in an untracked file, with a status letter and the lines added and deleted.
  - Evidence: `src/facts.rs:595-617`; check `diff`
- [x] **DIFF-003**: The system shall give `?` as the status of untracked files, and no line counts for binary files and for repositories inside the worktree.
  - Evidence: `src/facts.rs:566-573, 604-617`; check `diff`
- [x] **DIFF-004**: The system shall leave out ignored files, and files that were touched but have the same content.
  - Evidence: `src/facts.rs:595-617`; check `diff`
- [x] **DIFF-005**: When main was merged into the branch, the system shall not list what came from main.
  - Evidence: `src/facts.rs:579-581`; check `diff_shapes`
- [x] **DIFF-006**: While a file is in conflict, the system shall list it once.
  - Evidence: `src/facts.rs:641-646`; check `diff_shapes`
- [x] **DIFF-007**: Where `--patch` is given and the output is no terminal, the system shall print a patch that `git apply` takes on a checkout of the base, whatever the git settings for diffs are, except for binary files.
  - Evidence: `src/facts.rs:619-630`, `src/main.rs:512-516`; check `diff`
- [x] **DIFF-008**: If main is not known, the branch has no commit, or it shares no history with main, then the system shall fail and say which of these it is.
  - Evidence: `src/facts.rs:577-581`; check `diff_shapes` (the case without a commit is in no check)
- [x] **DIFF-009**: Where `--json` is given to `diff`, the answer shall have base, commits and files, and patch only with `--patch`.
  - Evidence: `src/facts.rs:543-550`; check `diff`

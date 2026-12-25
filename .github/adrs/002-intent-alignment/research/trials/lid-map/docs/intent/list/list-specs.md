# List specs

Prefix `LIST`. Design: [list-design.md](list-design.md). A check is named by its function in `check/`.

## Finding

- [x] **LIST-FIND-001**: When `wtt list` runs, the system shall list every linked worktree of every repository below the folders in `WTT_ROOT`, or below `~/Programming` when that is not set.
  - Evidence: `src/main.rs:198-217`; check `lists_all` (the default root is in no check)
- [x] **LIST-FIND-002**: While it looks for repositories, the system shall follow no links, skip folders named `target`, `node_modules`, `.venv` or `__pycache__`, and not go below a folder that holds a `.git` folder.
  - Evidence: `src/git.rs:344-361`; check `walk`
- [x] **LIST-FIND-003**: Where no `--repo` is given, the system shall also list the repository of the current folder, and inside a submodule the one around it.
  - Evidence: `src/main.rs:205`, `src/git.rs:364`; checks `current_folder`, `submodule_cwd`, `bare`
- [x] **LIST-FIND-004**: Where `--repo PATH` is given to `list`, the system shall list only the repository that PATH lies in, and fail when there is none.
  - Evidence: `src/main.rs:200`; check `one_repo`
- [x] **LIST-FIND-005**: If git cannot read a repository, then the system shall name it on stderr and still list the others, with exit code 0.
  - Evidence: `src/main.rs:190-217`; check `broken`
- [x] **LIST-FIND-006**: If only the main checkout of a repository is broken, then the system shall still list its linked worktrees.
  - Evidence: `src/git.rs:411-417`; check `broken`

## Reading

- [x] **LIST-READ-001**: When it only reads (`list`, `go`, `diff`, and `clean` without `--yes`), the system shall change no file in a repository and leave no temporary file.
  - Evidence: `src/git.rs:224-300`; checks `writes_nothing`, `diff`, `clean`
- [x] **LIST-READ-002**: When it only reads, the system shall fetch nothing, also not the missing objects of a partial clone.
  - Evidence: `src/git.rs:239`; check `partial_clone`
- [x] **LIST-READ-003**: The system shall give the same list whatever `GIT_DIR` and other variables in the caller's environment point git at.
  - Evidence: `src/git.rs:226-234`; check `caller_environment`

## The list

- [x] **LIST-SHOW-001**: The system shall name a worktree by its path below `.github/worktrees`, else by its folder, and a main checkout by its repository.
  - Evidence: `src/git.rs:73-77, 460`; check `names`
- [x] **LIST-SHOW-002**: While a rebase or bisect runs in a worktree, the system shall show the branch that it began on.
  - Evidence: `src/git.rs:392-401`; check `operation_branch`
- [x] **LIST-SHOW-003**: Where `--all` is given, the system shall list main checkouts too.
  - Evidence: `src/main.rs:241`; check `lists_all`
- [x] **LIST-SHOW-004**: Where `--json` is given, `list` shall answer with `worktrees`, each with exactly the fields repo, name, path, branch, head, main_checkout, state, finished, committed, ahead, behind, changed, untracked, ignored, busy, blockers and size, in that order.
  - Evidence: `src/facts.rs:16-34`; check `fields`
- [x] **LIST-SHOW-005**: If something about a worktree cannot be found out, then the system shall give null for it and not an empty value.
  - Evidence: `src/facts.rs:14, 80`; checks `missing`, `unknown`
- [x] **LIST-SHOW-006**: Where `--size` is given, the system shall show the bytes on disk that du counts, and null when du fails.
  - Evidence: `src/facts.rs:107-119`; check `size`
- [x] **LIST-SHOW-007**: The text list shall have one line for each worktree below its repository, with an age that does not depend on the time zone.
  - Evidence: `src/main.rs:270-295, 364`; check `list_text`
- [x] **LIST-SHOW-008**: The list shall leave out what is in the trash, as TRASH-NOTE-001 tells it.
  - Evidence: `src/git.rs:425-426`; check `trash_hidden`
- [x] **LIST-SHOW-009**: When it lists, the system shall ask most questions once for a repository and start git no more often for each worktree than check `git_calls` allows.
  - Evidence: `src/git.rs:62-71, 109`; check `git_calls`

## Naming and going

- [x] **LIST-GO-001**: When `wtt go` gets the exact name, branch or REPO/NAME of one worktree, the system shall print its path.
  - Evidence: `src/main.rs:438-456`; check `go`
- [x] **LIST-GO-002**: When nothing has that exact name, `wtt go` shall take the one worktree that holds the word in REPO/NAME or its branch in any case, and a main checkout only when no linked worktree does.
  - Evidence: `src/main.rs:441-448`; check `go`
- [x] **LIST-GO-003**: If no worktree or more than one matches a word given to `go`, `diff`, `remove` or `land`, then the system shall fail and list the paths that matched.
  - Evidence: `src/main.rs:421-430`; checks `go`, `diff_shapes`, `forms`
- [x] **LIST-GO-004**: When `diff`, `remove` or `land` looks for a worktree, the system shall take an exact name, branch, REPO/NAME or path, and never a part of a name.
  - Evidence: `src/main.rs:397-408`; check `forms`
- [x] **LIST-GO-005**: If the folder of the worktree is gone or holds something else, then `go` and `diff` shall fail.
  - Evidence: `src/main.rs:411-418, 445`; checks `go`, `diff_shapes`
- [x] **LIST-GO-006**: Where the zsh function from `wtt shell` is loaded, `wtt go PART` shall change the shell's folder to the worktree, and every other command shall run as without it, with its exit code.
  - Evidence: `src/main.rs:460-472`; check `shell`

# Feature Specification: wtt, every git worktree from one program

**Feature Branch**: `001-wtt`
**Created**: 2026-12-25
**Status**: Backfilled
**Source**: Generated from the existing implementation (`src/`), its checks (`check/`) and `README.md`. `vendor/` is left out.

## Backfill Notice

> ⚠️ This spec was generated from existing code via `speckit.sync.backfill`.
> It documents current behavior, not original intent.
> Review carefully and update to reflect desired behavior.

The code and the checks cite `ADR-001` (removal rules), `ADR-002` (JSON shapes, states, look, screen) and `FORBIDDEN.md`. None of them is in this repository, so they were not read. Where a rule is said to come from them, this spec has it from the code and the checks.

Names in `code font` after a scenario are the checks that hold it. Run one with `.venv/bin/python check/run.py NAME`.

## Overview

`wtt` shows every git worktree of every repository in one place, creates and enters them, lands them, and clears away the finished ones. It is for one person who has many worktrees at once, some of them in use by programs or coding agents.

Its central promise: **nothing that exists only in a worktree goes away without being named, and what goes away can be brought back for 14 days.** Known tool caches are the one exception to the naming (FR-032).

It has two forms: commands, each with a text and a JSON answer, and a full-screen list that opens when `wtt` is started alone in a terminal.

### Terms

- **Repository**: a git repository, known by the git folder that all its worktrees share.
- **Main checkout**: the checkout that the repository was made with. Every other one is a **linked worktree**.
- **Main**: the branch that work lands on (FR-013). Not the same as the main checkout.
- **Blocker**: a reason not to remove a worktree, with the names of what is concerned (FR-025).
- **Finished**: the worktree's state is `merged` or `squashed`.
- **Trash**: a folder in the repository's shared git folder that holds removed worktrees.

## User Scenarios & Testing

### User Story 1 - See every worktree and how far it is (Priority: P1)

As a developer with worktrees in many repositories, I want one list that says for each what branch it is on, whether its work is in main, and what is in the way of removing it, so that I know what is going on without entering any of them.

**Why this priority**: Every other story decides on these facts. Removing, cleaning and landing use the same ones.

**Independent Test**: Make several repositories with worktrees below one folder, set `WTT_ROOT` to it, run `wtt list --json`, and compare with what git, `du` and `lsof` say.

**Acceptance Scenarios**:

1. **Given** several repositories below the root, one of them deep in folders, **When** I run `wtt list`, **Then** every linked worktree is listed once with its repository, branch and commit, and with `--all` the main checkouts too (`lists_all`).
2. **Given** a branch that was merged, squashed, rebased or cherry-picked into main, taken back, changed again or never merged, **When** I list, **Then** its state is the right one in each of the recorded histories (`histories`).
3. **Given** local main and origin's main have diverged, **When** I list, **Then** a branch counts as finished only if both hold its work (`diverged`).
4. **Given** settings that hide files from `git status`, **When** I list, **Then** changed, untracked, ignored and hidden files are still counted and named (`counts`, `file_blockers`).
5. **Given** a program that has its folder or an open file in a worktree, **When** I list, **Then** it is named with its process number, and one beside the worktree is not (`busy`).
6. **Given** one repository that git cannot read, **When** I list, **Then** the others are listed, the broken one is named on stderr, and the exit code is 0 (`broken`).
7. **Given** any repository, **When** I only list it, **Then** no file in it changes and no temporary file stays (`writes_nothing`).

---

### User Story 2 - Remove a worktree without losing anything, and get it back (Priority: P1)

As a developer, I want to remove a worktree and its branch in one step, be stopped when something would be lost or is in use, and be able to undo the removal, so that clearing up is never a risk.

**Why this priority**: This is the promise of the program.

**Independent Test**: Fill a worktree with commits, staged and unstaged edits, untracked, ignored and hidden files; remove it with `--force`; run git's own cleaning; restore it; compare every file and what git says.

**Acceptance Scenarios**:

1. **Given** a worktree with work that is only there, **When** I run `wtt remove NAME`, **Then** it exits with 1, names every blocker with its files or commits, and changes nothing (`remove_and_restore`, `blockers`).
2. **Given** the same worktree, **When** I add `--force`, **Then** the folder moves to the trash, its branch goes, and the answer names what was forced (`remove_and_restore`).
3. **Given** a worktree in the trash and then `git worktree prune` and `git gc --prune=now`, **When** I run `wtt restore ID`, **Then** files, modes, times, index, branch, reflog and git's settings are as they were (`remove_and_restore`).
4. **Given** a program in the worktree, **When** I remove it, also with `--force`, **Then** it stays and the program and its process number are named, also if the program came in at the last moment (`program_inside`).
5. **Given** a removal or restore that was killed at any step, **When** I run it or the other one again, **Then** the job is ended and nothing is lost (`kill_remove`, `kill_restore`, `kill_any_time`).
6. **Given** something at the old path, or a branch of that name at another commit, **When** I restore, **Then** it refuses, says what is in the way, and changes nothing (`restore_refused`).
7. **Given** a rebase or bisect in progress, **When** the worktree is removed with `--force` and restored, **Then** git goes on with it (`operations`).

---

### User Story 3 - Land a branch into main (Priority: P1)

As a developer, I want to bring main up to date, merge a worktree's branch into it and clear the worktree away with one command, so that finishing work is one step that either succeeds or changes nothing.

**Why this priority**: It is the usual end of a worktree's life, and it moves the branch that everything else rests on.

**Independent Test**: Push a commit to origin from elsewhere, run `wtt land NAME`, and compare with a twin repository where plain git did `fetch`, `merge --ff-only`, `merge --no-ff`, `worktree remove` and `branch -D`.

**Acceptance Scenarios**:

1. **Given** a branch with commits and an origin that has moved on, **When** I land it, **Then** main has the very merge commit that plain git would make on top of origin's main, the worktree is in the trash, and nothing is pushed (`land_event`).
2. **Given** a conflict with main, **When** I land, **Then** the files in conflict are named and no file, index or local ref has changed (`land_conflict`).
3. **Given** a file of mine in main's checkout that the landing would write, **When** I land, **Then** it stops, and my file and main are as before (`land_in_the_way`).
4. **Given** a worktree with uncommitted files or a program in it, **When** I land, **Then** it stops before the merge with the blockers that the list shows, commits excepted (`land_blocked`).
5. **Given** a branch that is merged already, **When** I land it, **Then** main is brought up to date, no second merge is made, and the worktree is removed (`land_states`).
6. **Given** a landing that was killed at any step, **When** I run it again, **Then** it ends with exactly one merge commit (`land_killed`).
7. **Given** the merge is done but a program came into the worktree, **When** the removal is refused, **Then** the answer has exit code 1, the merge commit and the blocker, and a second run ends it (`land_program_comes`).

---

### User Story 4 - Start new work from an up-to-date main (Priority: P2)

As a developer, I want a new worktree and branch that start from what is on origin right now, so that I do not begin on old code.

**Why this priority**: It is frequent, but plain git can do it by hand.

**Independent Test**: Push to origin from elsewhere, run `wtt new NAME`, and check that the branch starts at the pushed commit.

**Acceptance Scenarios**:

1. **Given** somebody has just pushed, **When** I run `wtt new fix/login` anywhere in the repository, **Then** main moves to the pushed commit and `.github/worktrees/fix/login` is a worktree on a branch `fix/login` that starts there (`new_event`).
2. **Given** a name that is taken here, on origin or on disk, or that git does not allow, **When** I run `new`, **Then** it refuses and leaves nothing behind (`new_taken`, `new_names`).
3. **Given** main has diverged or cannot be moved, **When** I run `new`, **Then** it stops and says why (`new_stops`).
4. **Given** origin cannot be reached, **When** I run `new`, **Then** it goes on from the last known main and says so (`new_offline`).
5. **Given** any new worktree, **When** I look at the main checkout, **Then** its status is clean (`new_exclude`).

---

### User Story 5 - Work from one screen (Priority: P2)

As a developer, I want a full-screen list where I move, filter, look at a diff, and do every one of these jobs with a key, so that I do not have to type names or remember commands.

**Why this priority**: It is the daily way in, but all it does is there as a command too.

**Independent Test**: Start `wtt` in a terminal emulator, press keys, and check both the screen and what git says afterwards.

**Acceptance Scenarios**:

1. **Given** a terminal, **When** I start `wtt` alone, **Then** the names are there first and take keys, the facts follow, and the sizes come last (`screen_names_first`).
2. **Given** a selected worktree, **When** I press Enter with the zsh function set up, **Then** the shell is in that worktree (`screen_shell`).
3. **Given** a program in a worktree, **When** I press `x` and `y`, **Then** I am told what is in the way; after I end it, the same keys remove the worktree, and `t`, Enter and `y` bring it back (`screen_event`).
4. **Given** any question, **When** I press any key but `y`, **Then** nothing changes (`screen_remove`).
5. **Given** any way of leaving, a signal or a crash included, **When** the screen ends, **Then** the terminal is as it was (`screen_leaves`).
6. **Given** very long, wide or hostile names and any window size, **When** the screen draws, **Then** the frame stays whole (`screen_sizes`).

---

### User Story 6 - Clear away all finished worktrees (Priority: P2)

As a developer, I want to see which worktrees are finished and remove them all at once, so that they do not pile up.

**Why this priority**: It saves the most time, and rests on stories 1 and 2.

**Independent Test**: Prepare finished, blocked, recent and unfinished worktrees; run `wtt clean` and then `wtt clean --yes`.

**Acceptance Scenarios**:

1. **Given** finished worktrees, **When** I run `wtt clean`, **Then** it lists those that can go and those that stay with the reason, and changes nothing (`clean`).
2. **Given** the same, **When** I run `wtt clean --yes`, **Then** just those that nothing blocks move to the trash (`clean`).
3. **Given** a finished worktree whose HEAD moved within the last day, **When** I clean, **Then** it is kept as `recent`, since an agent may be between two steps (`clean`, `screen_clean`).

---

### User Story 7 - Keep main up to date everywhere (Priority: P3)

As a developer, I want main fast-forwarded to origin in every repository with one command, so that I do not have to visit each.

**Independent Test**: Push to several origins, run `wtt update`, and compare with twins where plain git did the same.

**Acceptance Scenarios**:

1. **Given** origin has moved, **When** I run `wtt update`, **Then** refs, files, index and status are as plain git leaves them, whether main is in the main checkout, in a linked worktree or checked out nowhere (`update_event`).
2. **Given** a repository whose main diverged, is blocked or cannot reach origin, **When** I update, **Then** the others are still updated and that one is reported with its reason (`update_all`, `update_states`).
3. **Given** a remote that hangs, **When** I update, **Then** it is given up after 30 seconds and nothing stays running (`update_hangs`).

---

### User Story 8 - Go to a worktree and see what it changed (Priority: P3)

As a developer, I want to enter a worktree by a part of its name and see all that it changed since it left main, committed or not, so that I can pick up work fast.

**Independent Test**: Run `wtt go PART` and `wtt diff NAME --patch`; apply the patch to a checkout of the base and compare the files.

**Acceptance Scenarios**:

1. **Given** the zsh function, **When** I run `wtt go PART` and one worktree matches, **Then** my shell is in it (`shell`).
2. **Given** a part that matches several, **When** I run `wtt go PART`, **Then** it exits with 1, lists them, and my folder stays the same (`go`, `shell`).
3. **Given** commits, staged, unstaged and untracked files, **When** I run `wtt diff`, **Then** each commit and each file is named with its lines, and the patch turns the base into the worktree's text files (`diff`).

---

### User Story 9 - Look after the trash (Priority: P3)

As a developer, I want to see what the trash holds and how much disk it takes, and delete the old for good, so that the safety net does not fill my disk.

**Independent Test**: Remove worktrees, set their age back, and purge with several `--days`.

**Acceptance Scenarios**:

1. **Given** removed worktrees, **When** I run `wtt trash`, **Then** each is shown with its ID, branch, age, size and old path (`purge_by_age`).
2. **Given** some older than 14 days, **When** I run `wtt trash --purge`, or remove, clean or land in that repository, **Then** those are deleted for good and named (`purge_by_age`).
3. **Given** a program that uses something in the trash, **When** I purge, **Then** that one stays whole and is named (`purge_in_use`).
4. **Given** links or foreign folders in the trash, **When** I purge, **Then** nothing outside of it and nothing that is not wtt's is deleted (`purge_only_ours`).

### Edge Cases

- **Folder gone, or replaced by something else**: listed with the blocker `missing`; its file counts are not known. `go`, `diff` and `remove` refuse it.
- **A question without an answer** (git or lsof fails, a folder is unreadable): the blocker `unknown`, never an empty answer. Nothing is removed on it.
- **Detached HEAD, or a branch without a commit**: listed, removable and restorable. Such a worktree cannot land.
- **Bare repository**: its worktrees are listed when wtt is started inside it. `new` refuses, since there is no main checkout to put the worktree in.
- **Inside a submodule**: the repository around it is meant.
- **Repository moved while something is in the trash**: a restore puts it below the new place.
- **Repository copied with its trash**: both copies hold the same ID; a restore asks for `REPO/ID`, or for the whole path if the names are the same too. It never writes into the other copy.
- **Reftable repositories**: `remove`, `clean` and `land` refuse them, because a restore would not be exact.
- **Two wtt at once on one repository**: the second one waits for up to 30 seconds and then gives up with a message.
- **Branch checked out in two worktrees**: removing one leaves the branch and says so.
- **Somebody else changes the branch during a removal**: the branch stays where they put it.
- **HEAD of a removed worktree was moved on by hand**: a restore leaves HEAD there, puts the branch back at its own commit, and says that the worktree is not on it.
- **Names that differ only in case**: treated as the same branch name, because the disk may treat them so.
- **Names with control characters**: shown escaped in text, exact in JSON.
- **A partial clone**: nothing is fetched to answer a question. What cannot be told is not called finished.

## Requirements

### Functional Requirements

#### Finding repositories and worktrees

- **FR-001**: System MUST look for repositories below the folders in `WTT_ROOT` (several, separated by colons), or below `~/Programming` when it is not set.
- **FR-002**: The search MUST NOT follow symbolic links, MUST skip folders named `target`, `node_modules`, `.venv` and `__pycache__`, and MUST NOT look for further repositories inside one that it found.
- **FR-003**: System MUST add the repository of the current folder, also from a subfolder, a linked worktree or a submodule. With `--repo PATH` only the repository of that path counts.
- **FR-004**: System MUST name a repository that git cannot read on stderr and go on with the others. If only the main checkout is broken, its linked worktrees MUST still be found.
- **FR-005**: The name of a worktree MUST be its path below `.github/worktrees` if it lies there, else the name of its folder. A main checkout has the name of its repository.
- **FR-006**: Worktrees in wtt's trash MUST NOT be listed. A lock that somebody else set MUST never hide a worktree, wherever it lies.
- **FR-007**: During a rebase or bisect, System MUST show the branch that it began on.
- **FR-008**: Git variables in the caller's environment that point at another repository MUST NOT change any answer.

#### Facts

- **FR-010**: For each worktree System MUST report repository, name, path, branch, commit, state, whether it is finished, time of the last commit, commits ahead of and behind main, numbers of changed, untracked and ignored files, the programs in it, and the blockers. The size on disk MUST be reported only when asked for. What is not known MUST be null.
- **FR-011**: Asking (`list`, `diff`, `go`, `trash` without `--purge`, `clean` without `--yes`) MUST NOT change any file or ref of a repository, start a background program or fetch anything.
- **FR-012**: File counts MUST be those of the files that are really there, whatever the user's git settings hide.
- **FR-013**: Main MUST be the branch that `origin/HEAD` names if that exists, else `main`, else `master`, else unknown. Of the local main and origin's main, the one that contains the other MUST be used; if they have diverged, both.
- **FR-014**: The state MUST be one of:

  | State | Meaning |
  |---|---|
  | `main` | it is on main itself |
  | `new` | main has all of its commits, and there is no sign of a commit made on this branch |
  | `merged` | main has all of its commits, and the branch's reflog shows one made on it |
  | `squashed` | main has the whole effect of its work, but not its commits |
  | `open` | main lacks some of its work, or a rebase or bisect is in progress |
  | `detached` | it is on no branch |
  | `unknown` | it is not known which branch is main |

- **FR-015**: `squashed` MUST be said only if merging the branch would add nothing to main, both from git's own merge base and from where the branch began, and the branch had changed something. Without the branch's reflog, or when git cannot tell, the answer MUST be `open`. A merge driver from the settings MUST NOT influence it.
- **FR-016**: With a diverged main, a branch is finished only if it is finished against both.
- **FR-017**: A program is in a worktree if its folder or any open file is at or below it. The caller's own shell counts. wtt itself, the programs it started and git's fsmonitor daemon do not.
- **FR-018**: When `PH_SOCK` is set, System MUST ask `ph` for its panes and name the pane of a program if exactly one pane stands in that program's folder. If `ph` fails, the program is still shown.

#### Blockers

- **FR-025**: System MUST know these blockers and name what each concerns:

  | Kind | What is named | `--force` passes it |
  |---|---|---|
  | `changed` | tracked files that differ from the last commit, staged or not | yes |
  | `untracked` | untracked files | yes |
  | `ignored` | ignored files and folders that are no known cache | yes |
  | `hidden` | files marked assume-unchanged or skip-worktree that are on disk | yes |
  | `submodule` | submodules that are set up, or whose git folder is still there | yes |
  | `commits` | commits that nothing else would hold | yes |
  | `operation` | a rebase, am, merge, merge autostash, cherry-pick, revert or bisect in progress | yes |
  | `busy` | programs in it, with process numbers | no |
  | `locked` | the reason of a lock that is not wtt's | no |
  | `nested` | worktrees inside it, and repositories inside it that have worktrees elsewhere | no |
  | `main` | the main checkout, or a worktree on main | no |
  | `other-disk` | it is on another disk than the git folder | no |
  | `missing` | its folder is gone or holds something else | no |
  | `unknown` | a question that got no answer | no |
  | `recent` | for `clean` only: HEAD moved less than 24 hours ago, or it is not known when | not offered |

- **FR-026**: `commits` MUST include those of HEAD, the branch, the worktree's private refs, and those left behind by a switch away from a detached HEAD. Commits that another local branch, a tag or origin's main holds do not count; a push to another branch of origin is not enough. Amended and rebased commits are not named.
- **FR-027**: The list and every removal MUST use the same facts, so that they cannot disagree.
- **FR-028**: A refusal MUST name each blocker and, where there is one, the way out. `--force` MUST be suggested only if it would help. Text shows up to 10 names of a kind and points to `--json` for the rest.

#### Removing and restoring

- **FR-030**: `remove` MUST move the worktree's folder in one step into the trash in the repository's shared git folder, delete its branch, and give it an ID made of its name and the time.
- **FR-031**: `remove` MUST refuse and change nothing if there is a blocker. With `--force` it MUST go on if all blockers are ones that `--force` passes, and MUST name what it passed.
- **FR-032**: Ignored folders named `target`, `node_modules`, `.venv` or `__pycache__` MUST NOT block and are not named. They still move to the trash and come back.
- **FR-033**: After the move, System MUST look for programs once more, and put the worktree back if one is there or if that is not known.
- **FR-034**: Everything of the worktree MUST survive git's own cleaning (`git worktree prune`, `git gc`) while it is in the trash, also commits that only private refs, a stopped merge or a detached HEAD's log know.
- **FR-035**: The branch MUST stay, with a remark, if another worktree has it or if it moved during the removal.
- **FR-036**: `restore` MUST put back folder, branch, branch reflog, HEAD and an operation in progress. It MUST put back only the parts that are missing, and MUST NOT undo what somebody did since.
- **FR-037**: `restore` MUST refuse, changing nothing, if anything is at the old path, if the folder above cannot take it, or if the branch name is taken at another commit, checked out elsewhere, or in conflict with another branch name. It MUST say how to get that out of the way.
- **FR-038**: A removal, restore, landing or purge that was cut off at any point MUST leave the worktree in place, restorable, or marked as partly purged, and running a command again MUST end the job.
- **FR-039**: Only one wtt at a time MUST remove, restore or purge in a repository. Others wait for up to 30 seconds.
- **FR-040**: No other worktree may be changed by any of this.

#### Trash and clean-up

- **FR-045**: The trash MUST keep a worktree for 14 days. After that, the next `remove`, `clean --yes` or `land` in the same repository, or `trash --purge` in any, MUST delete it for good and name it.
- **FR-046**: `trash --purge --days N` MUST delete what is older than N days, and with 0 everything.
- **FR-047**: A purge MUST NOT follow links, MUST delete only what wtt put into the trash, and MUST leave whole whatever a program uses, everything when lsof gives no answer, and anything with another disk mounted in it.
- **FR-048**: What a purge has begun to delete MUST NOT be restorable, and the next purge MUST end it.
- **FR-049**: `clean` MUST list the finished worktrees, those that can go apart from those that are kept and why. Only with `--yes` may it remove, and then only finished ones without any blocker, `recent` included.

#### Main, new work and landing

- **FR-055**: `update` MUST fetch origin and fast-forward local main in every repository, those without linked worktrees included. Main MUST never move in any other way than forward.
- **FR-056**: `update` MUST report one result for each repository:

  | Result | Meaning | Exit code 1 |
  |---|---|---|
  | `updated` | main moved forward, by so many commits | no |
  | `current` | nothing to do, or there is no local main | no |
  | `ahead` | local main has commits that origin lacks, or origin has no such branch | no |
  | `no-remote` | there is no origin | no |
  | `unreachable` | origin gave no answer; main was still moved to the last known state if possible | yes |
  | `diverged` | both have commits of their own; main stays | yes |
  | `blocked` | something is in the way, and it is named; main stays | yes |

- **FR-057**: Main MUST NOT move if a file in its checkout would be overwritten (ignored ones included), if an operation is in progress there, if a git lock is held, if its folder is missing, or if it is checked out twice. Then no file and no local ref changes.
- **FR-058**: A fetch MUST NOT delete refs or tags whatever the settings say, MUST NOT ask for a password, MUST end after 30 seconds or at once on a signal, and MUST leave no program running. A user's own ssh command MUST be used as it is. If origin's branches would be written over local ones, there MUST be no fetch.
- **FR-059**: `new NAME` MUST make a worktree at `.github/worktrees/NAME` in the main checkout, on a new branch `NAME` that follows no other, from main after an update. Without a local main it starts from origin's and does not create a local one.
- **FR-060**: `new` MUST refuse a name that git does not allow, that exists here or on origin (also in another case), that conflicts with another branch, whose path is taken or known to git, or that lies inside another worktree.
- **FR-061**: `new` MUST stop if main is `diverged` or `blocked`, and MUST go on with a remark if origin is unreachable. After a failure nothing that it made may stay. A post-checkout hook that fails leaves the worktree, with a remark.
- **FR-062**: `new` MUST keep the main checkout's status clean, with one line in the repository's local exclude file if nothing ignores the folder already.
- **FR-063**: `land` MUST refuse before any merge if there is a blocker other than `commits`. It has no `--force`.
- **FR-064**: `land` MUST fetch, make the commit that `git merge --no-ff` would make (message `Merge branch 'NAME'`) on the newest main, move main to it, and then remove the worktree as `remove` does.
- **FR-065**: The merge MUST follow the user's merge drivers, attributes from main, rename settings and commit signing. The hooks `pre-merge-commit` and `commit-msg` are not run, and MUST be named if git would have run them.
- **FR-066**: `land` MUST NOT merge again what is merged already; it only brings main up to date and removes. It MUST refuse `new`, `squashed`, `detached`, `unknown` and main itself, each with its reason, and a diverged main.
- **FR-067**: On a conflict `land` MUST name the files, and no checkout, index or local ref may change.
- **FR-068**: Nothing may ever be pushed. `land` MUST say so, and how far main is ahead of origin.
- **FR-069**: If the merge is done but the removal is not, `land` MUST exit with 1 and give the commit and the reason.

#### Naming a worktree

- **FR-075**: `diff`, `land`, `remove` and `restore` MUST take an exact name, branch, `REPO/NAME` or path; `restore` also takes an ID, `REPO/ID` or the repository's path with the ID. They MUST NOT take a part of a name.
- **FR-076**: `go` MUST take an exact name, branch or `REPO/NAME`, else a part of one in any case, linked worktrees before main checkouts. It takes no path.
- **FR-077**: If nothing or more than one matches, System MUST exit with 1, list what matched, and do nothing.
- **FR-078**: `remove` of something that is in the trash already MUST say so and name the command that restores it.

#### Output

- **FR-080**: Every command MUST take `--json` and then print exactly one JSON document to stdout, an error included, as `{"error": ...}` with more fields where they help (`blockers`, `matches`, `commit`, `update`). Remarks go to stderr.
- **FR-081**: Exit codes MUST be 0 for done, 1 for not done, and 2 for wrong usage. An option that a command does not know is wrong usage. Options may stand anywhere before `--`; what follows it is never an option.
- **FR-082**: On a terminal, text MUST be drawn in a frame that fits the width. Names lose their middle when they are cut. In a pipe, with `--json`, or with a non-empty `NO_COLOR`, there MUST be no escape byte, and without `--json` the same text comes without the frame.
- **FR-083**: Green MUST mean finished (or an agent that is done), amber a blocker, and red an error. In a `ph` pane (`PH_PANE` is set) what glows has ph's two neon colours; elsewhere it turns through purple, blue and pink by its place.
- **FR-084**: Names from the disk or from git MUST be escaped in text, so that they can neither break a line nor speak to the terminal.

### CLI Commands

- **FR-090**: System MUST provide `wtt list [--all] [--size] [--repo PATH]`.
- **FR-091**: System MUST provide `wtt new NAME [--repo PATH]`, which prints the path of the new worktree.
- **FR-092**: System MUST provide `wtt go PART`, which prints the path of the one that matches.
- **FR-093**: System MUST provide `wtt diff WORKTREE [--patch]`: the base, the commits since then, and every file that differs from the base, uncommitted and untracked ones included, with status and lines. What came from main by a merge is not the worktree's own.
- **FR-094**: System MUST provide `wtt land WORKTREE`.
- **FR-095**: System MUST provide `wtt remove WORKTREE [--force]`.
- **FR-096**: System MUST provide `wtt restore ID`.
- **FR-097**: System MUST provide `wtt clean [--yes]`.
- **FR-098**: System MUST provide `wtt trash [--purge [--days N]]`. `--days` without `--purge` is wrong usage.
- **FR-099**: System MUST provide `wtt update [--repo PATH]`.
- **FR-100**: System MUST provide `wtt shell`, which prints a zsh function. With it, `wtt go` and Enter on the screen change the shell's folder; every other command passes through unchanged.
- **FR-101**: System MUST print the usage for `--help` or `-h`. `wtt` alone MUST open the screen if stdin is a terminal, else print the usage and exit with 2.

### The screen

- **FR-110**: The screen MUST list all linked worktrees below their repositories with branch, state, age, commits ahead and behind, size and blockers, and MUST take keys as soon as the names are there.
- **FR-111**: The keys MUST be:

  | Key | What it does |
  |---|---|
  | `j` `k`, arrows, Ctrl-j Ctrl-k | move, and stop at the ends |
  | Enter | leaves and goes to the worktree |
  | `/` | filters by a part of `REPO/NAME` or branch, as `go` does |
  | `d` | shows commits, files and patch |
  | `n` | asks for a name and makes a worktree in the selected one's repository, or in that of the current folder |
  | `x` | removes |
  | `l` | lands |
  | `c` | cleans up the finished ones |
  | `u` | updates every main |
  | `t` | shows the trash; Enter restores from there |
  | `?` | shows the keys |
  | Esc | ends typing, closes a panel, clears the filter, or leaves |
  | `q` | closes a panel, or leaves |
  | Ctrl-C | leaves at once |

- **FR-112**: Whatever changes something MUST be asked first and done only on `y`. The question MUST show the known blockers. Pasted text MUST never act as a command.
- **FR-113**: Only one change MUST run at a time. Leaving with `q`, Esc or Enter MUST wait for it; Ctrl-C and signals stop it, and what they leave can be ended by running the command again.
- **FR-114**: The programs that the screen itself starts MUST never count as being in a worktree.
- **FR-115**: The screen MUST give the terminal back as it was however it ends. The exit code is 0 for leaving, 130 for Ctrl-C, 128 plus the number for a signal, 129 for a terminal that is gone, and 101 for a crash. Only the chosen path may be printed to stdout.
- **FR-116**: The last line MUST name the keys that make sense right now, as many as fit, and what is going on. From 16 lines on, the path and blockers of the selected worktree MUST stand below the list.
- **FR-117**: When it gets narrow, columns MUST give way in this order: ahead and behind, size, branch, age.
- **FR-118**: Selection, panels and numbers MUST move to their place within 200 ms. No key waits for that, and nothing is sent to the terminal while nothing changes. With `NO_COLOR` nothing moves.
- **FR-119**: After a change the list MUST be read again, keeping the selection, and a new or restored worktree MUST be selected.

### Key Entities

- **Repository**: main checkout or bare folder, shared git folder, linked worktrees, trash, main.
- **Worktree** (`list` → `worktrees[]`): `repo`, `name`, `path`, `branch`, `head`, `main_checkout`, `state`, `finished`, `committed`, `ahead`, `behind`, `changed`, `untracked`, `ignored`, `busy`, `blockers`, `size`. Times are Unix seconds and sizes bytes.
- **Program** (`busy[]`): `pid`, `program`, `pane`.
- **Blocker** (`blockers[]`): `kind`, `names`.
- **Trashed worktree** (`trash[]`, `removed`, `purged[]`): `id`, `repo`, `path`, `branch`, `head`, `time`, `size`.
- **Changes** (`diff`): `base`, `commits[]` (`commit`, `subject`), `files[]` (`path`, `status`, `added`, `deleted`; status `?` is untracked, null lines mean binary or a repository inside), and `patch` if asked for.
- **Update** (`update` → `repos[]`): `repo`, `main`, `result`, `detail`.
- **Other answers**: `new` → `path`, `branch`, `update`. `go` → `path`. `shell` → `shell`. `restore` → `path`, `branch`. `remove` → `removed`, `forced`, `purged`. `land` → `commit` (null if it was merged already), `removed`, `purged`. `clean` → `finished`, `kept`, `removed`, `purged`. `trash` → `trash`, `purged`.

## Dependencies

- **Other specs**: none. This is the first one and covers the whole program.
- **Programs**: `git`, `lsof` and `du`. Without `lsof` nothing is removed or purged.
- **Optional**: `ph` for panes and agent states, zsh for the shell function, ssh for remotes.
- **Environment**: `WTT_ROOT`, `WTT_JOBS` (how many questions run at once; the number of processors if not set), `NO_COLOR`, `PH_PANE`, `PH_SOCK`.

## Assumptions

- macOS only. The README says that Linux is not tried, though the code has a branch for it.
- One user on one machine. Programs that `lsof` does not show to this user are not seen.
- The remote that counts is called `origin`.
- Removing worktrees relies on the disk being able to move a folder in one step.

### Out of Scope

- Pushing, pull requests, and landing by squash or rebase.
- Resolving conflicts.
- Shells other than zsh for changing the folder.
- `--force` from the screen: there a blocked worktree can only be looked at.

## Success Criteria

- **SC-001**: After any run of commands, every file and commit is in its place, in the trash and restorable, or was named when it went (`nothing_lost`: 25 random runs each time).
- **SC-002**: A worktree restored after `git gc --prune=now` is identical in content, mode, time and git state to what was removed.
- **SC-003**: A kill before or after any changing step of a removal, restore or landing loses nothing, and one more run ends the job.
- **SC-004**: The state is right in all histories of `check/facts.py`, and no unfinished branch among them is called finished.
- **SC-005**: Landing gives the same commit hash as plain git with the same dates, and the same refs, files, index and status once the trash is purged.
- **SC-006**: Listing changes no file in any repository.
- **SC-007**: A remote that does not answer holds up `update` for no more than about 30 seconds and does not stop the other repositories.
- **SC-008**: A list starts git no more often than `git_calls` allows: 3 times for each worktree in the simple case and up to 5 more to recognise a squash, besides a fixed number for each repository.
- **SC-009**: The screen draws 250 worktrees, and its frame stays whole at every tested size from 23×6 to 200×50.

## Points to Decide

Found while reading. The spec above describes what the code does; each of these may or may not be wanted.

1. **[NEEDS CLARIFICATION] Unread repositories are missing from the JSON.** `list`, `clean`, `trash` and `update` name them on stderr only and still exit with 0. A script that reads just the JSON cannot tell that something is missing.
2. **[NEEDS CLARIFICATION] A restore from the screen passes only the ID** (`src/screen.rs:618`). When a repository was copied with its trash, that ID is there twice, so the screen can only say so and the command line is needed.
3. **[NEEDS CLARIFICATION] A branch whose commits all came by cherry-pick is not recognised as finished.** The code looks for a reflog entry that begins with `commit` (`src/facts.rs:352`). Such a branch is `new` once merged and `open` once squashed, so `clean` never offers it. This errs on the safe side.
4. **[NEEDS CLARIFICATION] The caches are an exception to "nothing goes without being named".** The README does not mention it. A file of one's own in an ignored `target/` is removed without a word and is gone after the purge.
5. **[NEEDS CLARIFICATION] The README does not mention that `clean` keeps worktrees whose HEAD moved in the last 24 hours**, nor that `land` refuses squashed ones.
6. **[NEEDS CLARIFICATION] Documents and checks that are cited but absent**: `ADR-001`, `ADR-002`, `FORBIDDEN.md` (read by `make lint`) and `holdout/run.py` (run by `make holdout`). Either add them or take the references out.

## Implementation Notes

> These notes capture current implementation details that may or may not
> belong in the spec long-term.

- Rust, one binary, with `crossterm`, `serde`, `serde_json` and `libc`. All git work goes through the `git` program.
- The trash is `worktree-trash/` in the shared git folder. A trashed worktree stays registered with git and locked; the lock's reason holds, as JSON, all that a restore needs, so there is no state file. Refs below `refs/wtt/ID/` hold commits that `git gc` would otherwise delete.
- The path in that note is relative to the repository, which is why a moved or copied repository restores into itself. Notes with absolute paths from earlier versions are still read.
- Squash detection makes trial merges with `git merge-tree` and writes its objects to a temporary folder.
- `git for-each-ref` answers for all branches at once with `ahead-behind`; the code says that needs git 2.41, and asks commit by commit otherwise.
- The screen runs `wtt --json` itself for every action, so screen and commands cannot differ.
- The checks drive the built program from outside: 166 in six files, run by `check/run.py`.

## Verification of this Backfill

The release build succeeded, and 20 checks were run on 2026-12-25:

- **18 passed**: `histories`, `restore_refused`, `land_states`, `update_states`, `forms`, `purge_by_age`, `land_event`, `new_taken`, `writes_nothing`, `remove_and_restore`, `land_conflict`, `new_stops`, `file_blockers`, `fields`, `commit_blockers`, `both_copies`, `land_origins`, `update_in_the_way`.
- **2 could not run** because the sandbox gives no terminal: `look_plain`, `screen_look_plain`.

The other 146 were read but not run. Everything about the screen, the look on a terminal and programs inside a worktree therefore rests on reading the code and the checks.

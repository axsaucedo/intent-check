# What this project is for

`wtt` is for someone whose work is spread over many git worktrees in many repositories. It shows them all in one place, makes and enters them, lands them and clears away the finished ones, without losing work that exists nowhere else. (`README.md:3`)

Each entry is something a user can rely on, the most important first. The brackets say where it comes from. A `check/` source is what that check demands: the checks were read, not run (see the end).

## What a user can rely on

1. **A removed worktree can be brought back.** `remove` moves it to a trash with its edits, untracked and ignored files, commits and branch, and `restore` puts it back in its place as it was. (`README.md:22`, `check/effects.py:120`, `check/effects.py:1044`)

2. **Work that exists only in a worktree does not go without being named.** `remove`, `clean` and `land` leave a worktree alone and say what is in the way: changed, untracked, ignored or hidden files, submodules, a merge or rebase under way. `remove` and `clean` also name commits that nothing else holds; for `land` those commits are what lands. (`README.md:3`, `README.md:21`, `check/facts.py:590`, `check/facts.py:636`, `check/mainline.py:817`)

3. **A worktree that a program is using stays.** If a program or an agent stands in it or has a file open there, it is not removed, landed, cleaned or purged, not even with `--force`, and the program is named with its number. (`README.md:21`, `check/effects.py:161`, `check/effects.py:802`, `check/facts.py:843`)

4. **Not knowing counts as a no.** If wtt cannot find out what changed or who is in a worktree, it says so and removes nothing. (`check/facts.py:764`, `check/facts.py:873`, `src/main.rs:810`)

5. **`--force` gives up only what the trash can bring back.** It passes unsaved files, unmerged commits and unfinished git operations, and says what went along. It does not pass a program, a lock, a worktree inside, the main checkout, another disk, a missing folder or an unanswered question. (`README.md:21`, `src/facts.rs:209`, `check/effects.py:383`, `check/effects.py:432`)

6. **An interruption loses nothing.** If a removal, a restore or a landing is killed at any moment, the work is still in its place or restorable, and running the same command again finishes it. A landing finished this way still has only one merge commit. (`check/effects.py:258`, `check/effects.py:276`, `check/effects.py:358`, `check/mainline.py:683`)

7. **The trash keeps things for 14 days, unless the user empties it sooner.** After that, the next removal in that repository or `wtt trash --purge` deletes them for good and names them. Until then they take disk space, and `wtt trash` shows how much. (`README.md:22`, `src/main.rs:675`, `check/effects.py:733`)

8. **A restore overwrites nothing.** If something is at the old place by now, or the branch has moved on, it refuses, changes nothing and says what to do first. (`check/effects.py:449`, `check/effects.py:332`, `src/effects.rs:263`)

9. **Landing merges a branch into main and clears its worktree away in one command.** The merge commit is the one git would make, on top of the newest main that origin has. (`README.md:24`, `check/mainline.py:646`, `check/mainline.py:934`)

10. **A landing that cannot succeed changes neither files nor branches.** A conflict is reported with the names of the files, and one's own files in the main checkout are not overwritten. (`check/mainline.py:759`, `check/mainline.py:728`)

11. **Nothing is ever pushed.** After a landing wtt says so, and says how far main is ahead of origin. (`README.md:24`, `check/mainline.py:1098`)

12. **`clean` clears away only finished worktrees, and only when told to.** Without `--yes` it just shows the list. It leaves those that something is in the way of, and those whose HEAD moved within the last day. (`README.md:23`, `check/effects.py:888`, `src/effects.rs:103`)

13. **"Finished" means that the work is in main, merged or squashed.** When that is in doubt, the worktree does not count as finished: a new branch, a partly taken one, a squash that was taken back, or a main that differs from origin's. (`README.md:23`, `check/facts.py:444`, `check/facts.py:474`, `check/facts.py:569`)

14. **Main only ever moves forward.** `update` brings main up to date with origin in every repository. Where that cannot be done, main stays as it is and the reason is given; one repository that fails does not stop the others. (`src/mainline.rs:1`, `check/mainline.py:134`, `check/mainline.py:173`, `check/mainline.py:259`)

15. **A new worktree starts from an up to date main.** `new NAME` makes a branch and a folder of that name under `.github/worktrees`, and the main checkout stays clean. If the name is taken or main cannot be used, it refuses and leaves nothing behind; if origin does not answer, it goes on from the last known main and says so. (`src/main.rs:26`, `check/mainline.py:420`, `check/mainline.py:455`, `check/mainline.py:512`, `check/mainline.py:557`)

16. **All worktrees of all repositories are in one list.** For each one it shows the branch, whether it is finished, its age, how far it is from main and what is in the way of removing it, and on request its size on disk. A broken repository is named and does not hide the others. (`README.md:3`, `check/facts.py:17`, `check/facts.py:125`, `check/facts.py:988`, `check/facts.py:918`)

17. **Looking changes nothing.** Listing worktrees and showing a diff write nothing to a repository and fetch nothing. (`check/facts.py:542`, `check/facts.py:569`, `check/facts.py:1113`)

18. **One can go to a worktree by a part of its name.** With one line in `.zshrc`, `wtt go PART` and Enter on the screen change the shell's folder. (`README.md:11`, `check/facts.py:1022`, `check/facts.py:1064`, `check/screen.py:224`)

19. **A name that fits several worktrees is never guessed at.** wtt lists what matches and does nothing. Commands that act on a worktree take only its exact name, branch, REPO/NAME or path. (`check/effects.py:660`, `check/facts.py:1039`, `src/main.rs:420`)

20. **The daily work can be done from one screen.** It finds, compares, makes, enters, lands, removes, restores, cleans and updates, and anything that changes something asks for a `y` first. However it is left, the terminal is as it was before. (`README.md:7`, `src/screen.rs:1063`, `check/screen.py:174`, `check/screen.py:405`, `check/screen.py:278`)

21. **One can see what a worktree changed without entering it.** `diff` shows the commits, and every file that differs from where the branch left main, including files not yet committed or added. (`src/main.rs:28`, `check/facts.py:1092`, `check/screen.py:373`)

22. **Scripts can use every command.** With `--json` each one answers with a single document, also when it refuses. The exit code is 1 when something was not done and 2 for wrong usage. (`README.md:17`, `check/facts.py:194`, `check/lib.py:188`, `src/main.rs:46`)

23. **The user's own git settings hold when wtt changes something.** Merge drivers, file filters, commit signing and an own ssh command work as in plain git. The exception is pruning: tags and origin branches that only this repository still has are kept, whatever the settings say. (`check/mainline.py:964`, `check/mainline.py:312`, `check/mainline.py:1027`, `check/mainline.py:286`, `check/mainline.py:328`)

24. **A remote cannot hang wtt.** It never waits for a password, and it gives up on an origin that does not answer after 30 seconds. (`check/mainline.py:359`, `check/mainline.py:286`, `src/mainline.rs:23`)

25. **What it prints is safe to read and to pipe.** Colours always mean the same: green finished, amber in the way, red an error. A pipe, `--json` and `NO_COLOR` get none, and a strange file name cannot control the terminal. (`check/look.py:79`, `check/look.py:97`, `check/facts.py:988`, `src/look.rs:426`)

## Where documents, checks and code disagree

1. **"Without being named" has an exception.** `README.md:3` allows none. The code and a check pass over ignored folders called `target`, `node_modules`, `.venv` and `__pycache__` without a word (`src/git.rs:13`, `check/facts.py:233`). They do go to the trash, but the purge deletes them unnamed. Entry 2 follows the README.

2. **"The merge commit that git would make" is made without two hooks.** `README.md:24` does not say that `pre-merge-commit` and `commit-msg` are not run. The code only mentions it after the landing (`src/mainline.rs:573`, `check/mainline.py:1046`).

3. **What `--force` never passes.** `README.md:21` names only a running program. The code also stops at a lock, a worktree inside, the main checkout, another disk, a missing folder and an unanswered question (`src/facts.rs:209`). Entry 5 follows the code.

4. **`clean` waits a day.** `README.md:23` and the usage text (`src/main.rs:32`) do not mention that finished worktrees whose HEAD moved in the last day are kept (`src/effects.rs:103`, `check/screen.py:562`).

5. **"Finished" is not always what the README says.**
   - A merge that main has since taken back still counts as finished (`check/facts.py:390`).
   - A merged branch whose git history file (reflog) is gone counts as new, so `clean` never offers it (`check/facts.py:440`).

6. **"Every worktree of every repository" has gaps.** `README.md:3` and `src/main.rs:24` promise all of them.
   - Repositories inside another repository or in a cache folder are not found (`src/git.rs:343`, `check/facts.py:59`).
   - A bare repository is found only from inside it (`check/facts.py:88`).
   - The repository of the current folder is added, which `README.md:17` does not say (`check/facts.py:73`).

7. **Some repositories have no removal at all.** With git's reftable format, `remove`, `clean` and `land` refuse, also with `--force` (`src/effects.rs:97`, `check/review.py:102`). The README does not mention it.

8. **The branch does not always go.** `src/main.rs:30` says that `remove` deletes it. It stays if another worktree has it or if it moves meanwhile (`src/effects.rs:223`, `check/effects.py:615`).

9. **Refusals name everything on the screen, but not in the text output.** `check/screen.py:405` wants each thing named. The text of a command stops after ten names of a kind and points to `--json` (`src/main.rs:777`).

10. **Linux.** `README.md:17` says it is not tried, but the code has a part written for it (`src/effects.rs:543`).

11. **Files that are referred to but are not here.**
    - `ADR-001` and `ADR-002`, which the code and checks cite as the rules (`src/effects.rs:1`, `check/lib.py:7`, `check/facts.py:977`).
    - `FORBIDDEN.md`, which `make lint` reads (`Makefile:32`).
    - `holdout/run.py`, which `make holdout` runs (`Makefile:29`).
    - "Spike 1" and "spike 2" (`src/facts.rs:384`, `check/facts.py:367`).

## What to ask the owner

1. Can I see ADR-001 and ADR-002? They hold the rules, and everything here is inferred from what quotes them.
2. Is it right that the four cache folders go unnamed, even when someone put something of their own in one?
3. Should a landing refuse, or ask, when a hook would have been skipped? A user may rely on such a hook to block bad commits.
4. Should work that was merged and then taken back still count as finished, and so be offered by `clean`?
5. Trash is purged only by the next removal in the same repository. Is it meant to keep its disk space for ever in a repository that nobody touches?
6. Are the 14 days and the one day of waiting fixed promises, or may they change or become settings?
7. Is the JSON a stable interface for others? One check pins the exact fields of the list (`check/facts.py:977`), but no document promises that they stay.
8. Is wtt meant for others, or only for the owner? The default folder `~/Programming`, the place `.github/worktrees` and the look borrowed from `ph` (phactory) suggest one person's setup.
9. How much of the link with `ph` is a promise: the pane names, the agents' marks, the exact colours?
10. Are Linux, shells other than zsh, bare repositories and reftable to be supported later, or left out on purpose?
11. Which git versions must work? The README says only "the git that is there", while the code has a fallback for a git older than 2.41 (`src/git.rs:108`).
12. How fast must the list be? A check limits the calls to git with 170 worktrees in mind (`check/facts.py:939`), but no time is stated.
13. What does `FORBIDDEN.md` forbid and why, and what do the `holdout` checks demand that `check/` does not?

## How this was checked

The program was built and its usage text read. No check could be run: the sandbox refuses to write a file named `.gitconfig`, and `check/lib.py:62` writes one before every check. So the entries rest on reading the code, the checks and the README, not on seeing the checks pass.

# What wtt is meant to do

`wtt` is for a person on a Mac who has many git worktrees in many repositories, often with programs or coding agents at work in them. It shows them all in one place, makes and enters them, lands them on main, and clears away the finished ones, without losing work that exists only in a worktree.

## What a user can rely on

1. **Nothing that exists only in a worktree goes away without being named.** `remove`, `clean` and `land` stop and say what is there: changed, untracked, ignored and hidden files, submodules, unfinished git operations, and commits that nothing else holds. Caches that tools can fill again (ignored folders called `target`, `node_modules`, `.venv` or `__pycache__`) do not count. (README.md:3, README.md:21, check/facts.py:233, check/facts.py:590, check/facts.py:636)
2. **A removed worktree can be brought back as it was for at least 14 days.** `wtt restore` returns its folder with edits and ignored files, its branch and any git operation in progress. It works even if git's own clean-up ran meanwhile or the repository was moved. (README.md:22, check/effects.py:120, check/effects.py:544, check/review.py:80)
3. **A worktree that a program is using is never removed.** Not by `--force` either, and the program is named with its number. This includes the shell that the user stands in. (README.md:21, check/effects.py:161)
4. **`remove --force` passes only what the trash can keep.** It says what it took along. A lock, a worktree inside, another disk, a missing folder, a running program and main itself still stop it. (README.md:21, src/facts.rs:208, check/effects.py:383, check/effects.py:432)
5. **When wtt cannot find something out, it removes nothing.** If git or lsof gives no answer, that is said and counts as something in the way. (src/main.rs:810, check/facts.py:764, check/facts.py:873)
6. **A restore overwrites nothing.** If something is at the old place now, or the branch name was given to other work, it refuses, changes nothing and says what to do. (check/effects.py:449, check/review.py:149)
7. **The trash is emptied only by age or on request, and never beyond itself.** What is older than 14 days goes at the next removal in that repository, or with `wtt trash --purge`, which also takes another number of days. What is deleted is listed, and nothing outside the trash or in use by a program is touched. (README.md:22, src/main.rs:33, check/effects.py:733, check/effects.py:764, check/effects.py:802)
8. **An interrupted command loses nothing.** After a kill in the middle of a removal, a restore or a landing, the worktree is in its place or restorable, and running the command again ends the job. A landing does not merge twice. (check/effects.py:258, check/effects.py:276, check/mainline.py:683)
9. **"Finished" means that the work is in main, by a merge or squashed.** A new branch without work of its own is not finished, and neither is one that main holds only in part. If local main and that of origin have diverged, both must have the work. (README.md:23, check/facts.py:394, check/facts.py:414, check/facts.py:474)
10. **`clean` shows first and removes only with `--yes`.** It takes only finished worktrees that nothing is in the way of, and leaves those whose HEAD moved within the last day. It lists the finished ones that it keeps, with the reason. (README.md:23, src/effects.rs:65, check/effects.py:888)
11. **`land` makes the merge that git would make, then removes the worktree.** Main is brought up to date with origin first, and the merge commit is the one of `git merge --no-ff`, with the user's merge settings and signing. A branch that is merged already is only removed. (README.md:24, check/mainline.py:646, check/mainline.py:901, check/mainline.py:964, check/mainline.py:1027)
12. **A landing that is refused changes no file and no branch.** A conflict is named with its files, and so is a file of the user that the landing would overwrite. (check/mainline.py:728, check/mainline.py:759, check/mainline.py:817)
13. **Nothing is ever pushed.** After a landing the text says so, and how many commits main is ahead of origin. (README.md:24, check/mainline.py:659, check/mainline.py:1098)
14. **One list shows every linked worktree of every repository.** It looks in `~/Programming` or the folders in `WTT_ROOT`, and adds the repository of the current folder. A repository that git cannot read is named and does not hide the others. (README.md:3, README.md:17, check/facts.py:17, check/facts.py:73, check/facts.py:125)
15. **The list tells how each worktree stands.** It shows branch, state, age, commits ahead of and behind main, and what is in the way of removing it, with the disk size on request. (src/main.rs:24, check/facts.py:208, check/facts.py:251, check/facts.py:918, check/facts.py:988)
16. **`list` and `diff` change nothing in a repository.** No file in it is written and nothing is fetched. (check/facts.py:542, check/facts.py:569, check/facts.py:1113)
17. **`new NAME` makes a worktree and a branch from an up-to-date main.** It lies in `.github/worktrees/NAME` of the repository. A name that is taken here, on origin or on disk is refused with nothing left behind. If origin cannot be reached it starts from the last known main and says so. (src/main.rs:26, check/mainline.py:420, check/mainline.py:455, check/mainline.py:512)
18. **`update` only ever moves main forward, in every repository.** Where main has diverged or a local file is in the way it stays, and the reason is given. One repository that fails does not stop the others. (src/main.rs:35, check/mainline.py:134, check/mainline.py:173, check/mainline.py:259)
19. **`go PART` finds a worktree by a piece of its name or branch.** With the line for `.zshrc` the shell moves there. If several match, they are listed and the shell stays. (README.md:11, check/facts.py:1022, check/facts.py:1064)
20. **`diff` shows everything a worktree changed since it left main.** It names the commits and files, including edits that are not committed and untracked files, and shows the text with `--patch`. (src/main.rs:28, check/facts.py:1092)
21. **The screen does the daily work with single keys and asks before it changes anything.** It lists, filters, shows a diff, makes, lands, removes, cleans, updates and restores; removing by force and purging are left to the commands. Any key but `y` leaves things as they are, `?` shows the keys, and Enter goes to the selected worktree. (README.md:7, src/screen.rs:1063, check/screen.py:224, check/screen.py:405)
22. **The terminal is as it was after the screen, however it ends.** Leaving with `q` lets a removal that is running come to its end first. (check/screen.py:278, check/screen.py:443)
23. **Scripts can use every command.** Each takes `--json` and then prints one document. The exit code is 0 for done, 1 for not done and 2 for wrong usage, and there are no colours in a pipe. (README.md:17, src/main.rs:49, check/facts.py:194, check/look.py:97)
24. **A remote never holds wtt up for long.** It asks for no password on the terminal and gives up on a silent remote after 30 seconds, leaving nothing running. An ssh command that the user set is used as it is. (check/mainline.py:286, check/mainline.py:359)
25. **Two wtt at once do not get in each other's way.** The second one waits, and gives up with a message if the first takes too long. (check/effects.py:637, src/effects.rs:439)

## Where documents, tests and code disagree

- README.md:3 says that nothing goes without being named. src/facts.rs:408 leaves out ignored caches, and check/facts.py:603 wants that. Entry 1 follows the code.
- README.md:3 again: commits that `git reset` or an amend took off a branch are not named (check/facts.py:651 with check/facts.py:669, and check/review.py:216). Entry 1 follows the README, so today these commits are an exception to it. See question 1.
- README.md:23 and src/main.rs:32 do not say that `clean` keeps what moved in the last day. src/main.rs:715 and check/effects.py:916 do that. Entry 10 follows the code.
- README.md:24 says that `land` makes the merge commit git would make. The hooks `pre-merge-commit` and `commit-msg` do not run, and wtt only says so (src/mainline.rs:579, check/mainline.py:1046). Entry 11 follows the README and leaves the hooks open. See question 6.
- src/main.rs:26 says "from an up to date main". src/mainline.rs:349 goes on without origin, with a remark, and check/mainline.py:512 wants that. Entry 17 follows the code.
- src/main.rs:30 says that `remove` deletes the branch. It stays if another worktree has it (src/effects.rs:224, check/effects.py:615). The entries do not promise the deletion.
- src/main.rs:31 and README.md:22 give `restore` an ID only. src/main.rs:831 also takes a name, a branch or a path, and check/effects.py:660 wants that. No entry depends on it.
- README.md:17 and src/main.rs:43 name only `WTT_ROOT` and `~/Programming`. src/main.rs:205 adds the current repository, and check/facts.py:73 wants that. Entry 14 follows the code.
- src/main.rs:864 always ends a restore with "as it was". src/main.rs:854 may just have said that the worktree is not on its branch, because its HEAD moved since. Entry 2 speaks of the usual case.
- README.md:17 says that the git that is there will do. src/git.rs:108 gets no commit facts from a git older than 2.41. No entry names a version.
- Makefile:32 checks the crates against `FORBIDDEN.md`, and Makefile:29 runs `holdout/run.py`. Neither file is in this copy. As the lint recipe is written, it would go on without the list. This concerns only people who work on wtt.
- check/facts.py:977 and many comments refer to ADR-001, ADR-002 and "spikes", which are not in this copy. The entries follow the tests.

## Questions for the owner

1. Should commits that were reset away or amended, and that only the reflog still knows, be named before a removal? (entry 1)
2. Are the four cache names right for everybody, although an ignored `target` or `.venv` may hold something made by hand? (entry 1)
3. Is 14 days a promise, or only today's setting? (entries 2 and 7)
4. Is work that was merged and then reverted on main really finished? Today `clean` may take it (check/facts.py:390). (entry 9)
5. Is the one-day rule of `clean` meant for users to rely on? (entry 10)
6. Should `land` run the user's merge hooks, or refuse, instead of only saying that they did not run? (entry 11)
7. Should `new` stop when origin cannot be reached, or go on as it does now? (entry 17)
8. When git cannot read a repository, `list` says so only on stderr and exits with 0. Should the JSON or the exit code tell a script? (entries 14 and 23)
9. src/facts.rs:426 speaks of the programs "of this user". Must a program of another user, or of root, keep a worktree too? (entry 3)
10. Is the place `.github/worktrees` a promise? The README does not mention it. (entry 17)

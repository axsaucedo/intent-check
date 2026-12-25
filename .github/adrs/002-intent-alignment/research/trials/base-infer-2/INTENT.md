# What this project is for

`wtt` is for one person who has many git worktrees, in many repositories, often with programs or agents at work in them. It shows them all in one place, makes and enters them, merges them into main, and clears away the finished ones without losing work.

The most important comes first. In brackets is where each entry comes from.

## What a user can rely on

1. **No work goes away unnamed.** Before a worktree is removed, `wtt` names what exists only there: edits, untracked, ignored and hidden files, commits, submodules, and a merge or rebase under way. It refuses unless you force it. (README.md:3, README.md:21, check/facts.py:590, check/facts.py:636, check/effects.py:383)

2. **A removed worktree can be brought back as it was.** Removing moves it to a trash, and `wtt restore` returns its files, ignored files, uncommitted edits, branch and history to the same place. (README.md:22, check/effects.py:120)

3. **You have at least 14 days to change your mind.** Older trash is deleted for good only by the next removal in that repository or by `wtt trash --purge`. You can purge sooner by giving a number of days. (README.md:22, src/main.rs:674, check/effects.py:733)

4. **A worktree that is in use is never taken away.** If a program or an agent is in it, or has a file of it open, it stays, and you are told which program. `--force` does not change that, and if `wtt` cannot find out who is in it, it stays too. (README.md:21, check/effects.py:161, check/facts.py:843, check/facts.py:873)

5. **An interruption loses nothing.** If a removal, a restore or a landing is killed at any moment, the worktree is in its place or can be restored, and running the command again finishes the job. (check/effects.py:258, check/effects.py:276, check/effects.py:358, check/mainline.py:683)

6. **`--force` has fixed limits.** It passes only what the trash can keep. Main, a locked worktree, one with another worktree inside, one on another disk, one whose folder is missing, and one that could not be fully examined all stay. (README.md:21, src/facts.rs:208, check/effects.py:383, check/effects.py:432)

7. **A restore overwrites nothing.** If something is now at the old place, or the branch name now stands for other work, it refuses, says what is in the way and changes nothing. (check/effects.py:449, check/review.py:149)

8. **Nothing is ever pushed.** Landing and updating change only your own repositories, and after a landing you are told how far main is ahead of origin. (README.md:24, check/mainline.py:659, check/mainline.py:1098)

9. **Landing merges a branch into main and clears its worktree away in one command.** Main is first brought up to date, the result is the merge commit that plain git would make, and the worktree goes to the trash. (README.md:24, check/mainline.py:646, check/mainline.py:934)

10. **A landing that cannot go through leaves your work and main as they were.** Conflicts are named by file beforehand. A file of yours that is in the way, uncommitted work, or a main that has diverged from origin also stops it. (check/mainline.py:728, check/mainline.py:759, check/mainline.py:817, check/mainline.py:873)

11. **"Finished" can be trusted.** It means that the work really is in main, by a merge, a squash or a rebase. A new branch, work that main took back, and anything that cannot be decided do not count as finished. (README.md:23, check/facts.py:367, check/facts.py:444, check/facts.py:569)

12. **Cleaning up shows first and acts only on your word.** `wtt clean` lists the finished worktrees in every repository and removes them only with `--yes`. It keeps, with the reason, those where something is in the way or where work moved within the last day. (README.md:23, check/effects.py:888, src/effects.rs:103)

13. **Every worktree is in one list.** It covers all repositories below your chosen folders and shows branch, age, distance from main, uncommitted work, who is in it, whether it is finished and, if asked, its size. A repository that cannot be read is named and does not hide the others. (README.md:3, README.md:17, check/facts.py:17, check/facts.py:125, check/facts.py:918)

14. **Looking changes nothing.** Listing worktrees or showing what one has changed writes nothing to a repository and downloads nothing. (check/facts.py:542, check/facts.py:569, check/facts.py:1092)

15. **A new worktree starts from an up to date main.** `wtt new NAME` makes the worktree and a branch of that name. It refuses a name that is taken here or on origin, and a refusal leaves nothing behind. (src/main.rs:26, check/mainline.py:420, check/mainline.py:455)

16. **Main can be brought up to date everywhere at once, and only ever moves forward.** Where your own files, a diverged main or an operation under way stand against it, main stays and you are told why. One repository that fails does not stop the others. (src/main.rs:35, check/mainline.py:100, check/mainline.py:173, check/mainline.py:259)

17. **You can work without origin, and it never hangs on you.** New worktrees and landings go on from the last known main and say so. An origin that does not answer is given up after 30 seconds, and `wtt` does not stop to ask for a password. (check/mainline.py:512, check/mainline.py:873, check/mainline.py:359, src/mainline.rs:77)

18. **You get into a worktree by a part of its name.** With one line in your `.zshrc`, `wtt go PART` and Enter on the screen change your shell's folder. If several match, you see them and stay where you are. (README.md:11, check/facts.py:1022, check/facts.py:1064, check/screen.py:224)

19. **The whole job can be done from one screen.** `wtt` alone opens it, and there you can find, enter, compare, make, land, remove, restore, clean and update. It asks before it changes anything, and only `y` means yes. (README.md:7, src/screen.rs:1063, check/screen.py:174, check/screen.py:405)

20. **You can see what a worktree has changed without going there.** `wtt diff` shows its commits and files since it left main, including work not yet committed and new files. (src/main.rs:28, check/facts.py:1092, check/screen.py:373)

21. **Scripts can use every command.** With `--json` each one answers with a single document, errors included, and the exit code tells success, failure and wrong usage apart. (README.md:17, check/facts.py:194, check/lib.py:188)

22. **The screen is quick to use and leaves your terminal as it found it.** Names appear before the slower facts, keys work meanwhile, and the terminal is restored even after a crash or a kill signal. (check/screen.py:243, check/screen.py:278)

23. **Colours mean something, and you can do without them.** Among a worktree's facts, green is for finished, amber for what is in the way, and red for errors. Pipes, `--json` and `NO_COLOR` get plain text, and odd names cannot disturb the terminal. (check/look.py:79, check/look.py:97, check/facts.py:988, check/screen.py:890)

## Where documents, checks and code disagree

1. **Old trash deleted from the screen is not named.** The README says that nothing goes away without being named (README.md:3). A removal, clean-up or landing also deletes trash older than 14 days (src/main.rs:685). The command line names what it deleted (src/main.rs:622), but the screen does not mention it (src/screen.rs:550). I found this by reading. Entry 1 is written as the README means it.

2. **Some things are removed without being named.** The README says "nothing" (README.md:3). Ignored folders called `target`, `node_modules`, `.venv` or `__pycache__` are left out on purpose (src/git.rs:13, check/facts.py:233), and so are earlier versions of amended or rebased commits (check/review.py:216). The folders do go to the trash with the rest. I take the exceptions as intended.

3. **`clean` keeps more than the README says.** The README defines finished as merged or squashed (README.md:23). The code and checks also hold back whatever moved in the last day (src/effects.rs:103, check/effects.py:916). Entry 12 follows the code.

4. **"The merge commit that git would make" has an exception.** The commit is the same (check/mainline.py:660), but plain git would run the `pre-merge-commit` and `commit-msg` hooks. `wtt` does not run them and only says so (README.md:24, check/mainline.py:1046).

5. **Where it looks.** The README and the help name only `~/Programming` or `WTT_ROOT` (README.md:17, src/main.rs:43). The code and checks also add the repository of the current folder (src/main.rs:205, check/facts.py:73). A bare repository is found only from inside it (check/facts.py:88), although the README says "every repository" (README.md:3).

6. **"Every worktree" leaves out the main checkouts.** They appear in the list only with `--all` (README.md:3, src/main.rs:25), and the screen never shows them (src/screen.rs:328).

7. **`--help` ignores `--json`.** The README says that every command takes it (README.md:17), but `wtt --help --json` prints plain text (src/main.rs:78). I ran it.

8. **Green has a second meaning.** One check says that green is only for finished (check/look.py:79). Another gives green to an agent that is done (check/look.py:145). Entry 23 is limited to a worktree's facts for that reason.

9. **Documents and checks that are referred to are missing.** ADR-001 and ADR-002 are cited as the source of the rules (check/lib.py:7, src/effects.rs:1), but they are not here. `make holdout` needs a missing folder (Makefile:28). `make lint` reads a missing `FORBIDDEN.md`, so as written its list of crates that may not be used is empty (Makefile:32).

## What I would ask the owner

1. Can I have ADR-001, ADR-002 and `FORBIDDEN.md`? Do they promise anything that is not in this list, or contradict it?
2. Should the screen name the old trash that it deletes, or ask first?
3. Is it right that landing skips your hooks and only tells you afterwards, or should a hook be able to stop it?
4. Is leaving the four cache folders unnamed a rule for everybody, or should it be possible to change the list?
5. Is the one-day wait in `clean` a promise to users? If so, should the README say it?
6. Is the screen meant to have no way to force a removal? It never offers one (src/screen.rs:580).
7. Are 14 days and 30 seconds fixed promises, or only today's values?
8. Is `.github/worktrees/` meant as the place for new worktrees for everybody? It is fixed in the code (src/mainline.rs:327), and the README does not mention it.
9. Which versions of git must work? The README says only "the git that is there" (README.md:17), while a comment speaks of git older than 2.41 (src/git.rs:108).
10. Should repositories that use git's reftable format be supported one day? They can be listed, but `remove`, `clean` and `land` refuse them (check/review.py:102).
11. Is this for you alone, or for others too? The default folder, zsh, the Mac and the ties to `ph` and phactory (src/look.rs:1, src/facts.rs:491) point to one person's set-up.
12. When main has a name other than `main` or `master`, must the merge message still match git's? The code uses one fixed wording (src/mainline.rs:561), and I found no landing check with such a name.

## What was run

The program builds. I ran 14 checks by name. These 12 passed: `remove_and_restore`, `kill_remove`, `restore_refused`, `purge_by_age`, `land_event`, `land_conflict`, `land_hooks`, `update_event`, `new_event`, `histories`, `writes_nothing`, `current_folder`.

Two could not run in the sandbox: `program_inside` needs `ps`, and `screen_remove` needs a terminal. So entries 4, 19 and 22 rest on reading the checks and the code, not on a run. The remaining checks were read but not run.

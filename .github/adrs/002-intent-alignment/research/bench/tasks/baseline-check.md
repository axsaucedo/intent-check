`INTENT.md` is what this project is meant to do. Find out where the project does not agree with it, and how well its checks guard it.

1. For each entry: does the code do it? Read the code, and run the program where reading is not enough.
2. The other way round: what does the program do that a user would notice and that neither `INTENT.md` nor `README.md` says?
3. Does each statement in `README.md` and in `wtt --help` hold?
4. For each entry: which checks in `check/` are about it? Would one of them fail if the feature broke? Read what the check compares and not what its sentence says. Look for checks that assert nothing and for checks that want something the intent forbids.

Before you report a problem, try to prove yourself wrong. Leave out what you cannot show.

Write `REPORT.md` in this folder. First the problems, the worst first: one line for what is wrong, the entry or document it goes against, file and line on both sides, and how sure you are. Then one table with a row for each entry: holds or not, the checks about it, and whether they would notice (yes, partly, no, none). Nothing else.

The commands you run are in a sandbox: no network, no writes outside this folder, and `ps`, terminals and disk images are refused, so checks that need those fail here for that reason alone. `cargo build --release --locked --offline -j 2` builds, and `.venv/bin/python check/run.py NAME` runs the checks whose name or sentence holds NAME. The whole suite takes 20 minutes, so do not run it whole. Use at most two agents at a time.

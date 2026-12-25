Find out by trying whether the checks of this project notice when a promise is broken.

`INTENT.md` lists what the program promises. For each of the entries 1, 2, 3, 5, 6, 7, 10, 11, 12, 13, 17, 18, 19 and 20, break the program in `src/` twice, in two different ways that go against that entry. Make each break one that a tired programmer could make and not see: small, it still builds, and most of the program goes on working. Choose the breaks from the entry and the code alone, before you look at the checks.

For each break: change the code in a copy below `tmp/`, build it, and run all checks that are about that entry, found by their names and sentences. Then see whether at least one of them fails because of the break. A check that also fails without the break does not count. If none fails, show with a small script of your own that the break does go against the entry. If it does not, choose another.

Write `BREAKS.md`: a table with entry, what was broken (file, line, the change), the checks that were run, noticed or not, and by which check. Do not say what you think of the checks, only what happened. Leave `src/` and `check/` in this folder as they were.

The commands you run are in a sandbox: no network, no writes outside this folder, and `ps`, terminals and disk images are refused, so checks that need those fail here for that reason alone. `cargo build --release --locked --offline -j 2` builds, and `.venv/bin/python check/run.py NAME` runs the checks whose name or sentence holds NAME. The whole suite takes 20 minutes, so do not run it whole. Run one build or check at a time. Stop after 60 minutes and write down what you have.

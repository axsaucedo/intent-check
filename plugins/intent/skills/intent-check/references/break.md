# Prove the tests by breaking the program

Do this only when the user asked for `break`. It shows whether the tests really notice a broken promise.

Take the entries that the user named. If none are named, take five: those where a wrong verdict would hurt most.

For each entry:

1. **Choose two breaks from the entry and the code, before you look at the tests again.** Each is a mistake that a tired programmer could make and not see: small, it still builds, and most of the program goes on working.
2. **Make each one alone, in a fresh copy** in a temporary folder. Never in the project itself.
3. **Run the tests that are about the entry.** First without the break: a test that fails then does not count. Then with it.
4. **If no test fails,** show with a small script that the break does go against the entry. If it does not, choose another break.

Then add a part to `INTENT-REPORT.md`, "What happened when it was broken": a table with entry, what was broken (file, line, the change), the tests that ran, and noticed or not, and by which test. Under it, say where this contradicts your verdicts in the table of entries, and correct those.

Run one build or one test at a time. Stop after 60 minutes, and say which entries are left. Delete the copies.

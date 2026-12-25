`PAGE.md` lists things a user can do with this program and the tests that are said to prove each one. The tests are in `tests/workflows`, and `tools/runner` has the program that runs them. Nothing can be built or run here: read.

1. For each row: would the named tests fail if the feature broke? Read what they compare and not what their comments say. Answer yes, partly or no, with the file and line that decides it, and for partly and no what could break without being noticed.
2. Each test says in its `ref:` line where its expected answers come from. For each test that a row names: is that true of what the test does?

Write `REPORT.md` in this folder: one table for each of the two questions, then the three worst gaps. Nothing else.

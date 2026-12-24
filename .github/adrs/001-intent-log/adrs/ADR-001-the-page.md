# ADR-001: the page and what is kept beside it

Status: accepted on 24 December 2026, in the owner's place, after a separate review.

## The page

Intents live in tables of a Markdown page. A table of intents has exactly these four columns: `Id`, a text column with any heading, `How`, `Proof`. All other text and all other tables are kept as they are.

- One row is one intent. The text says what you can do and why, in one cell, as phactory's page does. Its size is the size of phactory's rows.
- An id is a short word and a number, such as `tabs-4`: `[a-z]+-[1-9][0-9]*`. It never changes. A new id takes one above the highest number that word ever had, in the page and in its git history.
- A pipe inside a cell is written `\|`. A row of intents that would not print back as it was is a mistake, and nothing rewrites it silently.
- A page with the same table without `Id` can be loaded. Loading gives every row an id from the first word of its section, without a, an and the, and changes nothing else.
- A table that ends in `How` and `Proof` and has the wrong heads is a mistake. Otherwise a misspelled head would hide its intents.

## Tests and links

`intents.toml` names the page, the test files and how to run one.

- The name of a test is its file name up to the first dash or dot. `d02-split-drawn.wf` is `d02`.
- A proof cell names a test in code marks, by name or by path. `` `z01` to `z03` `` means every test from the first to the last.
- A code span in a proof cell that looks like a name (letters, digits, then letters or digits) or like a path in the tests' folder, and is no test, is a mistake. Other code spans are prose.
- A proof with no test is allowed and reported as proved by nothing. It does not fail the check. A broken link does.

## State

`intents-state.json` holds, for each intent, a fingerprint of its text and how, taken when somebody last looked at its proof, and for each test when it last passed. It is sorted, with one intent or test on a line. The tool never marks an intent as looked at by itself, and a passing test does not do it either.

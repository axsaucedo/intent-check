> The report of the run in the film, as the agent wrote it. It ran in a sandbox in which git could not be read, so it names no commit.

# Intent report

2026-12-25. No commit is available: git finds no repository from this folder. Checked: the whole project, `jot.py`, `test_jot.py`, `README.md` and all 5 entries of `INTENT.md`.

## 1. In short

2 of 5 entries hold (1, 2), 2 hold partly (4, 5) and 1 does not hold (3). What matters most is that notes can be lost: `export` onto the notes file wipes all of them, and `delete` never asks. All 4 tests pass, but one demands the missing question and one compares nothing.

## 2. What matters most

1. **Exporting to the notes file itself, for example `export jot.json`, destroys all notes.**
   - Against entries 4 and 5 (`INTENT.md:6`, `INTENT.md:7`). `jot.py:38` empties the target before `jot.py:39` reads the notes. The command fails with a traceback, the file has 0 bytes, and `list` then fails too.
   - **Wrong side:** `code`
   - **How sure:** `seen`

2. **`delete` deletes at once and never asks.**
   - Against entry 3 (`INTENT.md:5`). `jot.py:52-54` calls `delete` directly and nothing reads `--yes`, although the usage line offers it (`jot.py:44`). `delete --yes 1`, with the option first, ends in a traceback.
   - **Wrong side:** `code`, and the test `test_delete` (`test_jot.py:25-28`), which demands that `delete 1` without `--yes` deletes without a question.
   - **How sure:** `seen`

3. **If writing fails halfway, for example on a full disk, `add` and `delete` lose the notes that were there.**
   - Against entry 5 (`INTENT.md:7`). `jot.py:17` empties the notes file before `jot.py:18` writes the new content, and there is no copy to go back to.
   - **Wrong side:** `code`
   - **How sure:** `read`

4. **The export test passes whatever valid JSON `export` writes, even an empty list.**
   - Against entry 4 (`INTENT.md:6`). `test_jot.py:37` compares two lists and throws the result away, because there is no assertion.
   - **Wrong side:** `test`
   - **How sure:** `read`

5. **`list --oldest` shows the newest note first, like plain `list`.**
   - Against `README.md:7`. `jot.py:49-51` ignores all arguments of `list`. No test covers the option.
   - **Wrong side:** `not decided`: either the option is missing or the README is wrong. The intent does not mention it.
   - **How sure:** `seen`

## 3. Smaller things

- `jot.py:23`: the number of the newest note is given again after that note is deleted, so an old number can point to another note. No document says so (`seen`).
- `jot.py:38`: `export` overwrites an existing file without a word, and no document says so (`read`).
- `jot.py:39`: if the notes file cannot be read, `export` has already emptied the target, so an older good export is lost (`read`).
- `jot.py:54`, `jot.py:59`: `delete` and `export` without an argument, and `delete` with something that is not a number, end in a traceback and not in a message (`export` without an argument and `delete --yes 2` `seen`, the others `read`).
- `jot.py:48`: `add` without text saves an empty note, and `add --help` saves a note with the text `--help` (`seen`).
- `jot.py:22-25`: two `add` commands at the same moment can lose one of the notes, because nothing locks the file (`read`).

## 4. The entries

| Entry | Holds | Tests | Would they notice |
|---|---|---|---|
| 1. An added note survives a restart | yes | `test_add_and_list` | yes, each command is a new process |
| 2. `list` shows the newest first | yes | `test_add_and_list` | yes |
| 3. `delete` asks unless `--yes` | no, it never asks | `test_delete` | no, it demands the opposite, and no test uses `--yes` |
| 4. `export` writes all notes as valid JSON | partly, not onto the notes file | `test_export_writes_all_notes` | partly, it notices invalid JSON but not missing notes |
| 5. A failed command leaves the notes as they were | partly, not when `export` targets the notes file or a write fails | `test_failed_delete_keeps_notes` | partly, only for `delete` with an unknown number |

Not run: a failed write (problem 3) and a deliberately broken `export` (problem 4), because the permissions of this session refused those commands. Two `add` commands at once were not tried.

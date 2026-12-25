> The report of the run in the film, as the agent wrote it. It ran in a sandbox in which git could not be read, so it names no commit.

# Intent report

2026-12-25. No commit: git finds no repository here. Checked: the whole project, all 5 entries of `INTENT.md`, `README.md`, `jot.py` and `test_jot.py`.

## 1. In short

Two of the 5 entries hold (1 and 2), one holds partly (4), and two do not (3 and 5). What matters most is that `export` to the notes file itself erases all notes, and that `delete` never asks. All 4 tests pass, but none of them notices either fault, and one compares nothing.

## 2. What matters most

1. **`export` to the notes file erases every note.**
   - Against: entry 5 (`INTENT.md:7`). Code: `jot.py:38-39` empties the target before it reads the notes. After `export jot.json` the command fails, the file is empty, and `list` and `add` fail too. For the same reason, an export that fails because the notes file is damaged also empties an earlier good export.
   - **Wrong side:** `code`
   - **How sure:** `seen`

2. **`delete` deletes at once, without asking.**
   - Against: entry 3 (`INTENT.md:5`). Code: `jot.py:52-57` neither asks nor looks at `--yes`. The usage line (`jot.py:44`) offers `--yes`, but it changes nothing after the number, and before the number it ends in a traceback.
   - **Wrong side:** `code`. The test `test_delete` (`test_jot.py:25-28`) demands the wrong behaviour too: it runs `delete 1` without `--yes` and without an answer, and expects the note to be gone.
   - **How sure:** `seen`

3. **If saving breaks off, for example on a full disk, the notes are lost.**
   - Against: entry 5 (`INTENT.md:7`). Code: `jot.py:17-18` empties the only notes file and then writes it anew. `add` and `delete` both save this way.
   - **Wrong side:** `code`
   - **How sure:** `read`

4. **The export test passes even if notes are missing from the export.**
   - Against: entry 4 (`INTENT.md:6`). Test: `test_jot.py:37` compares two lists but asserts nothing, so the result is thrown away. The test only notices a missing file or invalid JSON.
   - **Wrong side:** `test`
   - **How sure:** `read`

5. **`list --oldest` shows the newest note first.**
   - Against: `README.md:7`. Code: `jot.py:49-51` ignores everything after `list` and reports no error.
   - **Wrong side:** `not decided`. Either the option is missing or the README promises too much. The intent does not mention it.
   - **How sure:** `seen`

## 3. Smaller things

- `jot.py:54`, `jot.py:59`: `delete` without a number, `delete abc` and `export` without a file end in a Python traceback and not in a message. The notes stay as they were.
- `jot.py:48`: `add` without text saves an empty note. No document says so.
- `jot.py:23`: when the note with the highest number is deleted, the next note gets the same number. No document says so.
- `jot.py:38`: `export` overwrites an existing file without a word. No document says so.
- `jot.py:60-62`: `--help` answers "unknown command". Only a call without arguments shows the usage.

## 4. The entries

| Entry | Holds | Tests about it | Would they notice |
| --- | --- | --- | --- |
| 1. An added note survives a restart | yes | `test_add_and_list`, each command is a process of its own | yes |
| 2. `list` shows the newest first | yes | `test_add_and_list` | yes |
| 3. `delete` asks unless `--yes` | no, it never asks | `test_delete` | no, it demands deletion without asking |
| 4. `export` writes all notes as valid JSON | partly, not when the target is the notes file | `test_export_writes_all_notes` | partly, invalid JSON yes, missing notes no |
| 5. A failed command leaves the notes as they were | no, a failed `export` erases them | `test_failed_delete_keeps_notes` | partly, only for `delete` with an unknown number |

Not run: a save that breaks off (problem 3), because the command that would force it was not permitted here.

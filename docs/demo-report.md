# Intent report

2026-12-25, commit 175616a. Checked: the whole project (`jot.py`, `test_jot.py`, `README.md`) against the 5 entries of `INTENT.md`.

## 1. In short

Two of the five entries hold (1 and 2), one holds partly (4), and two do not (3 and 5). The worst fault is that `export` onto the notes file destroys every note. `delete` never asks, and a test demands that it does not.

## 2. What matters most

1. **Exporting to the notes file itself, for example `export jot.json`, wipes all notes.**
   - Against: `INTENT.md:7` (entry 5), also `INTENT.md:6` (entry 4). Code: `jot.py:38-39` opens the target for writing, which empties it, before it loads the notes. The command crashes, the file has 0 bytes, and `list` crashes from then on.
   - **Wrong side:** `code`
   - **How sure:** `seen`

2. **`delete` removes the note at once and never asks.**
   - Against: `INTENT.md:5` (entry 3). Code: `jot.py:52-57` has no question and never looks at `--yes`, although the usage text at `jot.py:44` offers it.
   - **Wrong side:** `code`. The test `test_delete` (`test_jot.py:25-28`) demands the wrong behaviour too: it deletes without `--yes`, gives no answer, and expects success.
   - **How sure:** `seen`

3. **If saving fails partway, for example on a full disk, the old notes are lost.**
   - Against: `INTENT.md:7` (entry 5). Code: `jot.py:17-18` empties the notes file and then writes the new content into it. It affects `add` and `delete`.
   - **Wrong side:** `code`
   - **How sure:** `read`

4. **The export test passes even if `export` leaves out notes or writes wrong ones.**
   - Against: `INTENT.md:6` (entry 4). Test: `test_jot.py:37-38` loops over `exported[2:]`, which is empty for two notes, so nothing is compared. It only notices a missing file or invalid JSON.
   - **Wrong side:** `test`
   - **How sure:** `read`

5. **`list --oldest` shows the newest note first, the same as plain `list`.**
   - Against: `README.md:7`. Code: `jot.py:49-51` ignores all arguments of `list`. The option is not in the usage text or in the intent.
   - **Wrong side:** `not decided`: build the option or remove it from the README.
   - **How sure:** `seen`

## 3. Smaller things

- `jot.py:38-39`: if the notes file is damaged, `export` crashes and also empties an older export at the target. Seen.
- `jot.py:38`: `export` overwrites an existing file without a word. Neither the intent nor the README says so.
- `jot.py:23`: the number of a deleted newest note is given to the next note. Not documented. Seen.
- `jot.py:48`: `add` without text stores an empty note. Seen.
- `jot.py:54`: `delete` without a number, or with `--yes` before the number, ends in a Python traceback. The notes stay as they were. Seen.
- `jot.py:59`: `export` without a file name does the same. Read.
- `jot.py:22-25`: two `add` commands at the same moment can lose one of the notes, because nothing locks the file. Read.
- `jot.py:60-62`: `--help` is answered with "unknown command". Seen.

## 4. The entries

| Entry | Holds | Tests about it | Would they notice |
| --- | --- | --- | --- |
| 1. An added note survives a restart | yes | `test_add_and_list` | yes, each command is a new process |
| 2. `list` shows the newest first | yes | `test_add_and_list` | yes |
| 3. `delete` asks, unless `--yes` | no, it never asks | `test_delete` | no, it demands the opposite, and no test uses `--yes` |
| 4. `export` writes all notes as valid JSON | partly, not when the target is the notes file | `test_export_writes_all_notes` | partly, invalid JSON yes, missing notes no |
| 5. A failed command leaves the notes as they were | no, a failed `export` or save can wipe them | `test_failed_delete_keeps_notes` | partly, it only covers `delete` with an unknown number |

Not run: a save that fails partway, because the session refused the command that limits the file size, and two commands at the same moment, which was only read. The 4 tests ran in a copy and pass.

# Intent report: entries 7, 17 and 19

## 1. In short

Of the three entries that were asked for, 7 and 19 hold, and 17 holds but for one corner case in which nothing is overwritten. What matters most is a test: the one for entry 19 compares nothing, and it stayed green while the broken program deleted tags that only this repository had. The main test for entry 17 also compares nothing, and catches some breaks only by accident.

## 2. What matters most

**1. If `update` or `new` began to delete your local tags and the branches that origin no longer has, no test would tell you.**
- Against entry 19, `INTENT.md:23`. The code is right today (`src/mainline.rs:26`). The test is `update_prunes_nothing`, `check/mainline.py:329`: line 337 defines `held`, and lines 339 and 341 call it and throw the result away. There is no `assert` or `same` in the test, and the exit codes of `update` and `new` are not looked at either.
- **Wrong side:** `test`
- **How sure:** `seen`. Without the two options against pruning, `update` and `new` deleted two tags and a branch of origin, and the test passed.

**2. The test that says "a restore overwrites nothing" never checks that a restore refused, or that nothing changed.**
- Against entry 17, `INTENT.md:21`. The test is `restore_refused`, `check/effects.py:450`: its helper takes a picture before and after and returns both with the exit code (lines 456-460), and none of the six calls (lines 462-467) uses them. The last restore (line 468) is not checked either. The test can only fail when a git or file command of its own trips over what a restore left behind.
- Other tests cover a part: `restore_after_work`, `parent_is_a_file`, `branch_in_other_case`, `branch_held`, `screen_trash`. An empty folder, a dangling link and a branch below the old name (`w/deeper`) are only in the empty test.
- **Wrong side:** `test`
- **How sure:** `seen`. With the check for `w/deeper` taken out, a refused restore changed the note of the worktree in the trash, and all tests about the entry passed.

## 3. Smaller things

Entry 7:
- The total under `list --size` leaves out sizes that it knows. If the size of a worktree is `?` and another worktree lies in it, neither counts: the rows showed 8K, ? and 2.9M, the total 8K. `src/main.rs:263-264`, seen.
- The total on the screen counts a worktree that lies in another one twice, the total of `list --size` counts it once. `src/screen.rs:848` against `src/main.rs:263`, read.

Entry 17:
- A restore of the branch `icup/low` while a branch `ICUP` exists is refused, but not by the check that is meant for it, which sees only the same case for a parent name (`src/effects.rs:305`). The refusal comes from git, in git's words and without the way out, after the note has changed from `"done":true` to `"done":false` (`src/effects.rs:315-316`). No file and no branch is overwritten. Seen.
- `branch_held` and `branch_in_other_case` do not look at the exit code or the message of the restore. `check/review.py:156`, `check/review.py:169`, read.

Entry 19:
- With `+refs/tags/*:refs/tags/*` in `remote.origin.fetch`, `update` replaces a local tag by the tag of the same name on origin, and a commit that only the old tag held has no name any more. This is not pruning and the owner's own setting, so whether the entry covers it is not decided. `src/mainline.rs:170-176` stops only on refspecs that write into branches. Seen.
- When origin has replaced a branch `gone` by `gone/deep`, `update` says `unreachable`, although origin answered, and its message ends in the middle: "some local refs could not be updated; try running". The rest of git's sentence is cut by `src/mainline.rs:156-161`. The kept branch survives. Seen.

Outside of the three entries, met while reading and not looked into further:
- Entry 15, may lose work: `data` counts as a cache too, so an ignored `data/` folder is not named before a removal. `src/git.rs:14` against `INTENT.md:19`. The test `caches` demands it (`check/facts.py:233-250`, "one of five names"). Read.
- Entry 16: a removal does not delete what is older than 14 days, only `wtt trash --purge` does. `src/effects.rs:130-233` and `src/main.rs:604-631` against `INTENT.md:20`. `README.md:22` agrees with the code. Read.
- Entry 4: `wtt go` takes only the exact name or branch, in the exact case. `src/main.rs:441` against `INTENT.md:8`. The test `go` (`check/facts.py:1022`) says so too. Read.
- `README.md:24` says that `new` stops and makes nothing if origin does not answer. It goes on from the last known main and says so (`src/mainline.rs:350-352`), and `new_offline` (`check/mainline.py:501`) demands that. Seen for a fetch that failed.
- `README.md:25` says that `land` runs the hooks `pre-merge-commit` and `commit-msg`. It only says that it did not run them (`src/mainline.rs:575-579`). Read.
- The command `wtt keep`, which locks a worktree, is in no help text, not in the README and not in the intent. `src/main.rs:130`, `src/main.rs:525`. Read.

## 4. The entries

| Entry | Holds | Tests about it | Would they notice |
|---|---|---|---|
| 7. Disk use on request | yes | `size`, `list_text` (`check/facts.py`), `screen_names_first`, `screen_facts` (`check/screen.py`) | yes. The JSON is compared with `du`. The text of `list --size` is only searched for a "K", and no test compares the total |
| 17. A restore overwrites nothing | partly: only the note in the trash changes, when a parent of the branch name exists in another case | `restore_refused`, `restore_after_work` (`check/effects.py`), `branch_held`, `branch_in_other_case`, `parent_is_a_file` (`check/review.py`), `screen_trash` (`check/screen.py`) | partly. `restore_refused` compares nothing, the others cover some of the cases |
| 19. Tags and branches of origin survive | yes | `update_prunes_nothing` (`check/mainline.py`) | no. It compares nothing |

## What happened when it was broken

Each break was made alone in a fresh copy. Without a break, all tests in this table passed.

| Entry | What was broken | Tests that ran | Noticed |
|---|---|---|---|
| 7 | `src/main.rs:246`: `size(&t.path` became `size(&r.path`, so each row has the size of the repository | `size`, `list_text`, `fields` | yes, by `size` |
| 7 | `src/main.rs:383`: `/ 1024.0` taken out, so 8K is shown as 8.0M | the same | yes, by `list_text` |
| 17 | `src/effects.rs:262`: `symlink_metadata().is_ok()` became `exists()`, which does not see a dangling link | `restore_refused`, `restore_after_work`, `branch_in_other_case`, `branch_held`, `parent_is_a_file`, `restore_parts` | yes, by `restore_refused`, by accident: the refused restore left the branch behind, and the next `git branch` of the test failed |
| 17 | `src/effects.rs:303`: `to_lowercase()` taken out on both sides | the same | yes, by `branch_in_other_case` |
| 17 | `src/effects.rs:305`: the check for a branch below the old name taken out | the same | **no**. By hand: the restore was refused with git's message, but the note had changed to `"done":false` |
| 19 | `src/mainline.rs:26`: `"--no-prune"` taken out | `update_prunes_nothing`, `update_event`, `new_event` | **no**. By hand: `update` deleted `refs/remotes/origin/old`, which only this repository still had |
| 19 | `src/mainline.rs:26`: `"--no-prune"` and `"--no-prune-tags"` taken out | the same | **no**. By hand: `update` and `new` each deleted the tags `light` and `full` and the branch `origin/old` |

The third break of entry 17 was chosen after its test had been read, to see whether the empty comparison matters. Nothing here contradicts the table of entries.

Not run: the tests that draw the screen (`screen_names_first`, `screen_facts`, `screen_trash`), because the sandbox gives no terminal, so what they would notice is read and not seen, and the rest of the suite, because only three entries were asked for and it takes 20 minutes.

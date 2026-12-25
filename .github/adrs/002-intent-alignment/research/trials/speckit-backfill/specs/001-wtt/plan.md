# Implementation Plan: wtt

**Branch**: `001-wtt` | **Date**: 2026-12-25 | **Spec**: [spec.md](spec.md)
**Context**: Backfilled from existing implementation. Documents current architecture.

## Summary

One Rust binary that asks git, `lsof` and `du` about every worktree, and removes, restores, creates and lands them. It keeps no state of its own outside of git.

## Technical Context

**Language/Version**: Rust, edition 2024
**Primary Dependencies**:
- `crossterm` — keys and raw mode for the screen
- `serde`, `serde_json` — JSON answers and the note in the lock
- `libc` — one-step rename, signals, terminal size
- `git`, `lsof`, `du` as programs; `ph` if there is one

**Storage**: git's own files, and `worktree-trash/` in each shared git folder
**Testing**: Python checks that drive the built program (`check/`), with `pyte` as the terminal
**Target Platform**: macOS
**Performance Goals**: few git calls per worktree (pinned by `git_calls`), work in parallel (`WTT_JOBS`)

## Architecture

| File | What it does |
|---|---|
| `src/main.rs` | arguments, commands, finding a worktree by name, text output |
| `src/git.rs` | reading: repositories, worktrees, refs, main, trial merges |
| `src/facts.rs` | state, blockers, programs, sizes, diff |
| `src/effects.rs` | remove, restore, purge |
| `src/mainline.rs` | fetch, update, new, land |
| `src/look.rs` | colours, frames, columns, cutting text |
| `src/screen.rs` | the full-screen list |

### Flow of a removal

1. Lock the repository against other wtt, and read it again.
2. Lock the worktree in git with a note that holds all that a restore needs.
3. Look at the facts. If something is in the way, unlock and refuse.
4. Move the folder to the trash in one step, and look for programs once more. If there is one, move it back.
5. Point git at the new place, hold loose commits by refs, let HEAD go of the branch.
6. Save the branch's reflog, delete the branch, mark the note as done.

### Flow of a landing

1. Check blockers and state. Fetch. Check again.
2. Merge in memory (`git merge-tree`), make the commit (`git commit-tree`).
3. Fast-forward main to it, together with its checkout.
4. Remove the worktree as above.

### Key Design Decisions

1. **The note is the lock's reason**: git keeps it, it stops `git worktree prune`, and there is no file that could disagree.
2. **Lock first, unlock last; every step looks before it acts**: a job that was cut off can be run again.
3. **Reading and changing use git in two ways**: reading turns off everything that writes or fetches; changing keeps the user's settings.
4. **Main only fast-forwards, to a commit made beforehand**: a conflict or a file in the way is known before anything changes.
5. **One function gives the facts**: list and removal cannot disagree.
6. **The screen runs the commands with `--json`**: there is one implementation of each action.

## Project Structure

```text
src/        the program
check/      the checks: facts, effects, mainline, screen, look, review; lib and run; picture draws the screen
Makefile    setup, build, run, picture, test, lint, count, holdout
```

## Dependencies

- No other spec.

## Testing

`make test`, or `make test ONLY=word`. The whole suite takes about 20 minutes. Some checks need `ps`, a terminal or disk images.

## Future Considerations

The code has no TODOs. Open questions are under "Points to Decide" in the spec.

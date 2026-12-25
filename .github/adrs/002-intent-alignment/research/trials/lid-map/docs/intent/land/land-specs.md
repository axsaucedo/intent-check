# Land specs

Prefix `LAND`. Design: [land-design.md](land-design.md). A check is named by its function in `check/`.

- [x] **LAND-001**: When `wtt land` gets a worktree whose state is `open`, the system shall fetch, make on the main that is ahead the same merge commit that `git merge --no-ff` makes, move main to it, and move the worktree to the trash.
  - Evidence: `src/mainline.rs:444-508, 547-585`; checks `land_event`, `land_shapes`
- [x] **LAND-002**: The system shall push nothing when it lands.
  - Evidence: `src/mainline.rs:444-594`; check `land_event`
- [x] **LAND-003**: If the branch conflicts with main, then the system shall name the files in conflict and change no file, index or local ref.
  - Evidence: `src/mainline.rs:554-560`; check `land_conflict`
- [x] **LAND-004**: If something other than `commits` is in the way of removing the worktree (STATE-WAY-001 to STATE-WAY-011), then the system shall refuse to land it before the fetch, with those blockers, and change nothing.
  - Evidence: `src/mainline.rs:456-457, 517-520`; check `land_blocked` (needs `ps`, not run here)
- [x] **LAND-005**: If main cannot move (MAIN-UPD-003), then the system shall not land and leave every file and local ref as it was.
  - Evidence: `src/mainline.rs:571-584`; checks `land_in_the_way`, `land_main_elsewhere`
- [x] **LAND-006**: If the local main and origin's main have diverged, then the system shall refuse to land.
  - Evidence: `src/mainline.rs:549-551`; check `land_origins`
- [x] **LAND-007**: If origin cannot be reached, then the system shall land on the last known main and say so on stderr.
  - Evidence: `src/mainline.rs:460-462`; check `land_origins`
- [x] **LAND-008**: When main has the commits of the branch already by a merge, `land` shall make no commit, bring main up to date and only remove the worktree.
  - Evidence: `src/mainline.rs:466-473, 524-525`; check `land_states`
- [x] **LAND-009**: If a worktree is new, squashed, on no branch, on main, or main is not known, then `land` shall refuse it and say which of these it is.
  - Evidence: `src/mainline.rs:523-533`; check `land_states`
- [x] **LAND-010**: If the worktree cannot be removed after the merge, then the system shall exit with 1 and give both the commit and what is in the way.
  - Evidence: `src/mainline.rs:476-484`; check `land_program_comes`
- [x] **LAND-011**: When a landing was killed at any step, a second `wtt land` shall end it, with one merge commit in all.
  - Evidence: `src/mainline.rs:452-455, 536-543`; checks `land_killed`, `land_cherry_picked`, `land_killed_writing`
- [x] **LAND-012**: Where `commit.gpgSign` is true, the system shall sign the merge commit, and land nothing if signing fails.
  - Evidence: `src/mainline.rs:563-567`; check `land_signed`
- [x] **LAND-013**: The system shall merge with the owner's merge drivers, rename settings and the attributes of main.
  - Evidence: `src/mainline.rs:552-555`; check `land_settings`
- [x] **LAND-014**: When git would have run a `pre-merge-commit` or `commit-msg` hook for the merge, the system shall name it as not run.
  - Evidence: `src/mainline.rs:573-580`; check `land_hooks`
- [x] **LAND-015**: If somebody switches the checkout of main to another branch while the merge is made, then the merge shall not go onto that branch.
  - Evidence: `src/mainline.rs:569-571`; check `land_switched`
- [x] **LAND-016**: When it has landed, the system shall say how many commits main is ahead of origin, if there are any and origin is known, and that nothing is pushed.
  - Evidence: `src/mainline.rs:498-506`; check `land_text`

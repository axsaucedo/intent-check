# Mainline specs

Prefix `MAIN`. Design: [mainline-design.md](mainline-design.md). A check is named by its function in `check/`.

## Update

- [x] **MAIN-UPD-001**: When `wtt update` runs and origin's main is ahead, the system shall leave refs, files, index and status as `git fetch` and a fast-forward do, wherever main is checked out.
  - Evidence: `src/mainline.rs:223-268`; check `update_event`
- [x] **MAIN-UPD-002**: The system shall never move main other than by a fast-forward; if main and origin's main have diverged, then `update` shall say `diverged` and change neither.
  - Evidence: `src/mainline.rs:229-244`; check `update_states`
- [x] **MAIN-UPD-003**: If a file, a lock, an operation, a missing folder or a second checkout of main is in the way, then `update` shall say `blocked` with the reason and change no file and no local ref.
  - Evidence: `src/mainline.rs:245-268`; checks `update_in_the_way`, `update_held`, `update_locked`
- [x] **MAIN-UPD-004**: If origin cannot be reached, then `update` shall say `unreachable`, still move main to what an earlier fetch brought, and exit with 1.
  - Evidence: `src/mainline.rs:205-217, 287`; check `update_states`
- [x] **MAIN-UPD-005**: When a fetch has no answer after 30 seconds, the system shall stop it with every program that it started.
  - Evidence: `src/mainline.rs:23, 104-153`; check `update_hangs` (needs `ps`, not run here)
- [x] **MAIN-UPD-006**: When one repository fails, `update` shall still go through all others, and exit with 1 at the end.
  - Evidence: `src/mainline.rs:283-304`; check `update_all`
- [x] **MAIN-UPD-007**: When it fetches, the system shall delete no tag and no branch of origin, whatever the prune settings say.
  - Evidence: `src/mainline.rs:26`; check `update_prunes_nothing`
- [x] **MAIN-UPD-008**: If `remote.origin.fetch` would write into local branches, then the system shall not fetch and say `blocked`.
  - Evidence: `src/mainline.rs:169-176`; check `update_odd`
- [ ] **MAIN-UPD-009**: When a person or the system asks `update`, `new` or `land` to end, the system shall not go on. *(Partly so: it holds while the fetch runs. After the fetch the signal is caught and nothing reads it.)*
  - Evidence: `src/mainline.rs:59-75, 122, 179-181`; check `update_hangs` covers the fetch only
- [x] **MAIN-UPD-010**: The system shall let ssh ask for no password, and use an ssh command that the owner set as it is written.
  - Evidence: `src/mainline.rs:88-97`; check `update_ssh`
- [x] **MAIN-UPD-011**: When it writes files, the system shall use the owner's filters, such as git lfs.
  - Evidence: `src/mainline.rs:77-100`; check `update_filter`

## New

- [x] **MAIN-NEW-001**: When `wtt new NAME` runs, the system shall bring main up to date and make the branch NAME at main with a worktree at `.github/worktrees/NAME`, without an upstream, and answer with its path.
  - Evidence: `src/mainline.rs:320-360, 408-414`; checks `new_event`, `new_text`
- [x] **MAIN-NEW-002**: If git does not take NAME as a branch name as it stands, then `new` shall fail and change nothing.
  - Evidence: `src/mainline.rs:321-323, 363`; check `new_names`
- [x] **MAIN-NEW-003**: If there is a branch here or on origin that differs from NAME at most in case, or anything at the place, then `new` shall fail, also when the fetch only just brought that branch.
  - Evidence: `src/mainline.rs:328-332, 368-405`; check `new_taken`
- [x] **MAIN-NEW-004**: If main is `diverged` or `blocked`, or has no commit, then `new` shall fail and leave no branch and no folder.
  - Evidence: `src/mainline.rs:341-344`; check `new_stops`
- [x] **MAIN-NEW-005**: If origin cannot be reached, then `new` shall start from the last known main and say so.
  - Evidence: `src/mainline.rs:349-351`; check `new_offline`
- [x] **MAIN-NEW-006**: If git fails to make the worktree, then the system shall take away the branch and the folders that it made; if only a post-checkout hook failed, it shall keep the worktree and report the hook.
  - Evidence: `src/mainline.rs:408-427`; check `new_hook`
- [x] **MAIN-NEW-007**: When nothing ignores the folder of worktrees yet, `new` shall add one line for it to `.git/info/exclude`, and never a second one.
  - Evidence: `src/mainline.rs:431-442`; check `new_exclude`
- [x] **MAIN-NEW-008**: If the repository has no main checkout, then `new` shall fail.
  - Evidence: `src/mainline.rs:369-371`; check `new_stops`

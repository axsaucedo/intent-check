# Breaks

28 breaks, two for each of 14 entries of `INTENT.md`. 24 were noticed, 4 were not. Each break was chosen from the entry and `src/` before `check/` was read, put alone into a copy, and built.

"Noticed" means that at least one check fails with the break and passes without it. "Do not count" are checks that were run too, but that fail here without the break as well.

| Entry | What was broken | Checks that were run | Noticed | By which check |
|---|---|---|---|---|
| 1 | 1a, `src/facts.rs:77`: `let (behind, ahead) =` became `let (ahead, behind) =`: the two numbers are swapped | `names`, `detached_unborn`, `fields`, `submodule_cwd`, `broken`, `counts`, `one_repo`, `walk`, `bare`, `current_folder`, `missing`, `odd_names`, `main_ahead` | noticed | `main_ahead` |
| 1 | 1b, `src/facts.rs:406`: the line `b'u' => s.changed.push(name(11)),` is gone: a file in conflict is not counted as changed | `names`, `detached_unborn`, `fields`, `submodule_cwd`, `broken`, `counts`, `one_repo`, `walk`, `bare`, `current_folder`, `missing`, `odd_names`, `main_ahead`, `operation_branch`, `lists_all`, `ahead_behind`, `list_text`, `which_main`. Do not count: `screen_facts` | not noticed |  |
| 2 | 2a, `src/facts.rs:359`: `*behind == 0 && at.tree != main_at.tree` became `*behind == 0 \|\| …`: a squashed branch is open once main has moved on | `partial_clone`, `main_ahead`, `other_states`, `diverged`. Do not count: `screen_clean`, `screen_facts` | noticed | `diverged` |
| 2 | 2b, `src/git.rs:100`: `if contains(o, l) => vec![o.clone()]` became `vec![l.clone()]`: with origin ahead, the older local main is asked | `partial_clone`, `main_ahead` | noticed | `main_ahead` |
| 3 | 3a, `src/mainline.rs:44`: `stops()` lost `Outcome::Diverged`: `new` goes on from a main that has diverged | `new_hook`, `new_offline`, `new_stops`. Do not count: `screen_empty`, `new_text`, `screen_new` | noticed | `new_stops` |
| 3 | 3b, `src/mainline.rs:327`: `repo.path.join(".github/worktrees")` became `from.join(…)`: the worktree goes below the folder that one stands in | `new_hook`, `new_offline`, `new_stops`, `new_event`. Do not count: `screen_empty`, `new_text`, `screen_new` | noticed | `new_event` |
| 5 | 5a, `src/facts.rs:242`: `\|\| e[0] == b'S'` is gone: skip-worktree files are not named | `unknown`, `status_fails`, `left_behind`, `reftable`, `repository_inside_named`, `fixed_blockers`, `merge_in_trash`, `deinit_submodule`, `left_behind_or_rewritten`, `branch_stays`, `file_blockers`. Do not count: `screen_remove`, `blockers` | noticed | `file_blockers` |
| 5 | 5b, `src/facts.rs:307`: `--branches`, `--tags` became `--tags`, `--branches`: the `--exclude` before them no longer applies to the branches, so commits of the branch are not named | `unknown`, `status_fails`, `left_behind`, `reftable`, `repository_inside_named`, `fixed_blockers`, `merge_in_trash`, `deinit_submodule`, `left_behind_or_rewritten`, `branch_stays`, `file_blockers`, `twins`, `operation_blockers`, `two_at_once`, `forms`, `commit_blockers`. Do not count: `screen_remove`, `blockers` | noticed | `commit_blockers` |
| 6 | 6a, `src/main.rs:710`: `.filter(… f.finished)` became `f.finished && f.blockers.is_empty()`: finished ones that something blocks are not shown | `reftable`. Do not count: `look_effects`, `screen_clean`, `clean` | not noticed |  |
| 6 | 6b, `src/main.rs:712`: `blockers.is_empty() && args.yes` became `\|\| args.yes`: removes without `--yes` | `reftable`. Do not count: `look_effects` | noticed | `reftable` |
| 7 | 7a, `src/main.rs:246`: `facts::size(&t.path, …)` became `&r.path`: each worktree shows the size of its repository | `fields`, `size` | noticed | `size` |
| 7 | 7b, `src/main.rs:383`: `bytes as f64 / 1024.0` became `bytes as f64`: sizes in the text are 1024 times too large | `fields`, `size`, `list_text`. Do not count: `screen_names_first`, `screen_facts` | noticed | `list_text` |
| 10 | 10a, `src/mainline.rs:561`: `-p onto -p tip` became `-p tip -p onto`: the parents of the merge commit are swapped | `land_program_comes`, `land_conflict`, `land_switched`, `land_signed`. Do not count: `land_text`, `screen_land`, `land_blocked` | noticed | `land_signed` |
| 10 | 10b, `src/mainline.rs:477`: `Mode::Plain` became `Mode::Clean` in the removal after the merge: a worktree whose HEAD moved in the last day stays | `land_program_comes`. Do not count: `land_text`, `screen_land`, `land_blocked` | noticed | `land_program_comes` |
| 11 | 11a, `src/effects.rs:333`: `holds(&had, &old)` became `holds(&old, &had)`: the reflog of the branch does not come back | `copied_repository`, `branch_held`, `note_from_before`, `parent_is_a_file`, `moved_repository`, `moved_repository_relative`, `branch_in_other_case`, `short_reflogs`, `merge_autostash`, `nothing_held_after`, `merge_in_trash`, `both_copies`, `submodule`. Do not count: `screen_trash` | noticed | `submodule` |
| 11 | 11b, `src/effects.rs:319`: `&note.tip` became `&note.head`: the branch comes back at the commit of HEAD, which differs during a rebase | `copied_repository`, `branch_held`, `note_from_before`, `parent_is_a_file`, `moved_repository`, `moved_repository_relative`, `branch_in_other_case`, `short_reflogs`, `merge_autostash`, `nothing_held_after`, `merge_in_trash`, `both_copies`, `submodule`, `restore_refused`, `operations`. Do not count: `screen_trash` | noticed | `operations` |
| 12 | 12a, `src/facts.rs:580`, `src/facts.rs:581`: the base is the tip of main (`main.tips.first()`) and not the merge base | `diff`. Do not count: `screen_diff` | noticed | `diff` |
| 12 | 12b, `src/facts.rs:621`: `[known(…), new(…)].concat()` became `known(…)`: untracked files are missing from `--patch` | `diff`. Do not count: `screen_diff` | noticed | `diff` |
| 13 | 13a, `src/main.rs:469`, `src/main.rs:467`: the `if args.json` branch of `shell` is gone: it always prints the text | `go`, `usage`, `fields`, `shell` | noticed | `shell` |
| 13 | 13b, `src/main.rs:848`: `return Ok(());` after the JSON of `restore` is gone: the text follows the JSON | `go`, `usage`, `fields`, `shell`, `restore_refused`, `restore_after_work`. Do not count: `look_plain` | noticed | `restore_after_work` |
| 17 | 17a, `src/effects.rs:287`: `other && (in_bin \|\| attach)` became `other && in_bin && attach`: a branch in the way is passed over when HEAD was not on it | `copied_repository`, `branch_held`, `parent_is_a_file`, `branch_in_other_case`, `restore_refused`, `restore_after_work`, `restore_parts`. Do not count: `screen_trash` | noticed | `restore_after_work` |
| 17 | 17b, `src/effects.rs:262`: `to.symlink_metadata().is_ok()` became `to.exists()`: a dangling link at the path is not seen before the branch is made | `copied_repository`, `branch_held`, `parent_is_a_file`, `branch_in_other_case`, `restore_refused`, `restore_after_work`, `restore_parts`. Do not count: `screen_trash` | noticed | `restore_refused` |
| 18 | 18a, `src/mainline.rs:580`: added after the merge of `land`: `git push --quiet origin main` | `update_all`, `new_event`, `land_event`, `update_states`, `land_origins`, `update_event`, `land_states`, `land_main_elsewhere`, `land_shapes` | noticed | `land_event`, `land_main_elsewhere`, `land_shapes` |
| 18 | 18b, `src/mainline.rs:236`: added where main is ahead of origin: `git push --quiet origin main` | `update_all`, `new_event`, `land_event`, `update_states`, `land_origins`, `update_event`, `land_states`, `land_main_elsewhere`, `land_shapes` | noticed | `land_event`, `update_states` |
| 19 | 19a, `src/mainline.rs:26`: `--no-prune` is gone from `FETCH` | `update_odd`, `update_prunes_nothing`, `new_stops`, `new_event`, `update_states`, `update_event` | not noticed |  |
| 19 | 19b, `src/mainline.rs:26`: `--no-prune --no-prune-tags` became `-c fetch.prune=false` in `FETCH`, which `remote.origin.prune` overrides | `update_odd`, `update_prunes_nothing`, `new_stops`, `new_event`, `update_states`, `update_event` | not noticed |  |
| 20 | 20a, `src/mainline.rs:557`: `if code == 1` became `if code > 1`: a conflict is not taken for one, and the merge is committed | `land_conflict`, `land_event`, `land_origins`, `land_settings`, `land_in_the_way`, `land_shapes`. Do not count: `screen_land` | noticed | `land_conflict`, `land_settings` |
| 20 | 20b, `src/mainline.rs:466`: `advance(…)` is called before `merge(…)`: main moves to origin's before the conflict is found | `land_conflict`, `land_event`, `land_origins`, `land_settings`, `land_in_the_way`, `land_shapes`. Do not count: `screen_land` | noticed | `land_conflict`, `land_in_the_way` |

## Checks that fail here without a break

| Check | Why |
|---|---|
| `screen_facts` | terminal |
| `clean` | `ps` |
| `screen_clean` | terminal |
| `new_text` | terminal |
| `screen_new` | terminal |
| `screen_empty` | terminal |
| `blockers` | `ps` |
| `screen_remove` | terminal |
| `look_effects` | terminal |
| `screen_names_first` | terminal |
| `land_blocked` | `ps` |
| `land_text` | terminal |
| `screen_land` | terminal |
| `screen_trash` | terminal |
| `screen_diff` | terminal |
| `look_plain` | terminal |

## How it was run

- The unbroken program was built from `src/` and ran all the checks named here first. A check that failed with a break was run again at once with the unbroken program, and counts only if it passed then.
- Each run used a new copy of the project below `tmp/`, with `check/` as it is. In a copy that was already there when a command began, the sandbox refused writes to `.git/hooks` and `.git/config`, so there the checks could not make their repositories. Results from such runs were thrown away.
- `src/` and `check/` in this folder were not changed.

## The breaks that were not noticed

What a script of our own (`tmp/proof.py`) saw in one small situation, with the program without the break and with it.

1b:

```
no proof yet
```

6a:

```
no proof yet
```

19a:

```
no proof yet
```

19b:

```
no proof yet
```

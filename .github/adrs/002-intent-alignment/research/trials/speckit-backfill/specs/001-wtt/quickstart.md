# Quickstart: wtt

See, create, enter, land and clear away every git worktree of every repository.

## Prerequisites

1. A Mac with git and lsof
2. Rust and `uv`, to build it (`make setup build`)
3. `wtt` on your PATH, and in `.zshrc`: `eval "$(wtt shell)"`

## Basic Usage

```bash
wtt                      # the screen; ? shows the keys
wtt list                 # every worktree
wtt new fix/login        # a worktree and a branch from an up-to-date main
wtt go login             # go there
wtt diff fix/login       # what it changed
wtt land fix/login       # merge it into main and remove it; nothing is pushed
```

## Options

| Option | Goes with | Description |
|--------|-----------|-------------|
| `--json` | every command | one JSON document |
| `--all` | `list` | the main checkouts as well |
| `--size` | `list` | size on disk |
| `--repo PATH` | `list`, `new`, `update` | only the repository of this path |
| `--patch` | `diff` | the text of the changes |
| `--force` | `remove` | goes on past what the trash can keep |
| `--yes` | `clean` | removes, not only shows |
| `--purge` | `trash` | deletes for good what is older than 14 days |
| `--days N` | `trash --purge` | another age; 0 is everything |

`WTT_ROOT` names the folders to look in. Without it, that is `~/Programming`.

## Examples

### Remove one and get it back
```bash
wtt remove login         # says what is in the way, if anything
wtt remove login --force
wtt trash                # shows the ID
wtt restore ID
```

### Clear away what is finished
```bash
wtt clean                # shows the list
wtt clean --yes
```

### Bring main up to date everywhere
```bash
wtt update
```

## Tips

- `--force` never passes a running program, a lock or a worktree inside.
- `clean` keeps a worktree whose HEAD moved in the last 24 hours. `wtt remove` takes it.
- What is in the trash still takes disk space until it is purged.

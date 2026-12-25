---
parent: high-level-design
prefix: CLI
---

# Command line

## Context and Design Philosophy

This is the part that lets a person type a `wtt` command, or a script call one, and understand the answer. It covers how arguments are read, how a command ends, what `--json` prints, and how everything drawn for a person looks.

It lives in the first half of `src/main.rs` (usage, parsing, failures) and in `src/look.rs` (colour, frames, columns). Each command's own behaviour belongs to the segment of that command.

## Commands and arguments

`command()` maps a name to a function, the options it takes, and the number of words after it (`src/main.rs:120-135`):

| Command | Options | Words |
|---|---|---|
| `list` | `--all --size --repo PATH` | 0 |
| `go` | | 1 |
| `diff` | `--patch` | 1 |
| `remove` | `--force` | 1 |
| `clean` | `--yes` | 0 |
| `restore` | | 1 |
| `trash` | `--purge --days N` | 0 |
| `new` | `--repo PATH` | 1 |
| `land` | | 1 |
| `update` | `--repo PATH` | 0 |
| `shell` | | 0 |

Every command also takes `--json`. Options may stand anywhere, also before the command. After `--` everything is a word (`src/main.rs:143`). Only arguments that begin with two dashes are options, so `-x` is a word, except that `-h` before `--` asks for help (`src/main.rs:78`). Arguments are kept as operating system strings, so a word need not be valid text.

`--days` needs `--purge` and a whole number from 0. A number too large to hold counts as the largest one (`src/main.rs:153-160`).

`--help` or `-h` prints the usage on stdout and exits with 0, whatever else was typed (`src/main.rs:78-80`).

## How a command ends

| Exit code | Meaning |
|---|---|
| 0 | done |
| 1 | not done, or not all of it: `failed()` |
| 2 | wrong usage: `usage()`; the usage follows on stderr |

A `Failure` carries the code, the text and further fields (`src/main.rs:47`). Without `--json` the text goes to stderr behind `wtt: `. When more than one worktree matched, they are listed in a frame (`src/main.rs:84-104`).

Three kinds of text go to stderr:

- an error, in red (`complain`, `src/main.rs:108`);
- a remark that is no error, dim (`remark`, `src/main.rs:113`);
- a refusal's frame of reasons (`refused`, `src/main.rs:579`).

The process gives SIGPIPE back its default action, so `wtt list | head` ends quietly (`src/main.rs:72-73`).

## Answers for a script

With `--json` a command prints one JSON document on stdout. A failure is a document with `error` and, where they apply, more fields such as `matches`, `blockers`, `commit` or `update`. Complaints and remarks still go to stderr as plain text. `update` prints its own document, so that the order of the fields is kept (`src/mainline.rs:298-302`).

`--help` is the exception: it prints the usage as text also with `--json`, because it returns before anything else is looked at (`src/main.rs:78`).

## The look

`look.rs` draws for a person only. Styling is asked for each stream by itself (`To::styled`, `src/look.rs:83`): the stream has to be a terminal, `--json` must not be set, and `NO_COLOR` must be unset or empty. Otherwise the same words come without frame, colour or cutting (`src/look.rs:127-135`).

| Ink | Used for |
|---|---|
| Glow, Title | frames, titles, and names or IDs that one can act on |
| Green | finished |
| Amber | something in the way |
| Red | an error |
| Dim | what matters less |
| Text | the terminal's own colour |

In a pane of ph (`PH_PANE` is set) what glows has exactly two colours, `(184,44,255)` and `(55,13,77)`, which ph's shader turns into light (`src/look.rs:12-14`). Outside of ph it turns through three stops by its place, one turn in 56 cells (`src/look.rs:15-17, 315`).

An agent's state has a mark (`src/look.rs:55-66`): working `◐`, blocked `▲`, done `●`, idle `○`, error `✕`, unknown `?`.

## Fitting text into columns

A frame is never wider than the terminal; 80 columns are assumed when the terminal does not know its width (`src/look.rs:93-99`). Columns named as able to give way shrink, the widest first, and the last named one keeps its room longest (`table`, `src/look.rs:322-352`). A single name loses its middle; text of several pieces loses its end (`fit`, `src/look.rs:364`).

Control characters in names are written as escapes (`plain`, `src/look.rs:427`). Widths come from a small table of ranges, "near enough" (`src/look.rs:431-439`).

## Decisions & Alternatives

| Decision | Chosen | Alternatives Considered | Rationale |
|----------|--------|------------------------|-----------|
| Argument parsing | Written by hand (`src/main.rs:137-188`) | A parsing crate | [inferred] Few dependencies: `Cargo.toml` has four, and `make lint` reads a list of crates that may not be borrowed |
| Colour of added and deleted lines | Plain and dim | Green and red | Green and red mean finished and error, and nothing else (`src/main.rs:488`) |
| Styling asked per stream | stdout and stderr each by itself | One answer for both | In the zsh function `wtt go` has a pipe for its answer and the terminal for errors (`src/look.rs:74-75`) |
| Names cut in the middle | Head and tail stay | Cut at the end | Both ends of a name tell it from others (`src/look.rs:363`) |
| Escapes in names | Shown as text | Printed as they are | A name may hold a line break or an escape that a terminal would obey (`src/look.rs:426`) |
| Usage error against failure | Exit 2 against 1 | One code | [inferred] Follows the usual convention, so a script can tell a typing error from a refusal |

## Open Questions & Future Decisions

### Deferred
1. The usage says `restore ID` (`src/main.rs:31`), but `restore` also takes a name, a branch, REPO/NAME or a path (check `forms`). Which one is meant to be promised?
2. The usage of `--json` with `--help` is text, not JSON. Unclear whether that is meant; no check covers it.
3. Colours and the shape of the JSON are said to be defined in ADR-002, which is not in this repository. The code is the only source here.
4. The order of JSON fields differs by command. `list`, `diff`, `new` and `update` keep the declared order; the others, and all failures but that of `update`, come in alphabetical order. Only for `update` is that said to be on purpose.

## References

- `src/main.rs`, `src/look.rs`
- Checks: `check/look.py`, and `usage` in `check/facts.py`
- Crates: `serde_json`, `libc`
- External: `NO_COLOR`, `PH_PANE`

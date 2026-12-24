# Spike 4: who wrote the expected answer

**Result: the label can be read, but it cannot be trusted.** Of 22 workflows that say `ref: tmux`, one compares with tmux. Run on 24 December 2026 on the frozen copy. Code: [page/refs.py](page/refs.py), which uses the parser of [spike 3](page.md). The workflows were read, not run. Their runner is not in the snapshot.

```
cd .github/adrs/001-intent-log/research/spikes/page
python3 refs.py kinds | sample | join
```

## What the labels claim

All 220 workflows have exactly one `ref:` line.

| `ref:` | Workflows | Kind claimed |
|---|---|---|
| `own` | 194 | agent's own |
| `tmux` | 22 | real program |
| the real Claude Code, the real Copilot CLI | 2 (`r06`, `r07`) | real program |
| the log of macOS on the owner's machine | 1 (`a08`) | recording |
| the owner, with a date and 2 quotes | 1 (`a11`) | owner's word |

No label claims a published specification, and none is missing.

## The 26 that are not own, read by hand

- **`tmux`: 1 right, 21 wrong as a comparison.** Only `c02` asks tmux (14 `tmuxcopy` steps) and compares the copied text with its answer. The other 21 compare with numbers and texts written in the file, such as `p1.size=48x26`.
  - 9 of the 21 name tmux in their comment as the model for the behaviour (`d12`, `d16`, `d18`, `e01`, `f2d`, `h02`, `m02`, `w12`, `z01`). `e01` and `z01` also describe behaviour that is deliberately not tmux's.
  - 12 never mention tmux outside the label (`c04`, `d02`, `d04`, `d05`, `d08`, `d21`, `d24`, `f1e`, `i02`, `w02`, `w05`, `w06`). `d04` compares ph with ph.
- **The other 4 tell where a finding came from.** The steps use a fake agent and a fake notifier. The log, the session and the versions are not stored beside them. The story is plausible and cannot be checked from the snapshot.

## 20 of the own, read by hand

Seed 20261224: `a01 a09 d14 d26 f2c f7 g06 j05 k03 k04 l01 l22 o03 p03 q09 s04 v03 w07 w14 y03`.

- **18 are right, 1 is wrong, 1 is mixed.**
- Wrong: `q09` quotes the owner with a date for its main rule, as `a11` does, but says `own`.
- Mixed: `v03` has 11 cases. One takes the shader's number from `crc32`, a program that is not ours. The rest are its own.
- `l22` runs a real zsh and `g06` a real git, but what they should show is written in the file. That is a real environment, not an outside answer.
- Outside the sample, seen in passing: `f5c` says in a comment that tmux 3.4 copies the same rows, and `r04` was "found in the real run". Both say `own`. I did not read the other 174 in full.

## Joined with the page: intents proved only by the agent's own answers

| Workflows judged by | Only agent's own | Some outside kind | No workflow |
|---|---|---|---|
| the label as written | 127 (79%) | 31 | 3 |
| the label, corrected by hand (`a08`, `a11`, `q09`, `r06`, `r07` believed) | 151 (94%) | 7 | 3 |
| what the steps compare with | 156 (97%) | 2 | 3 |

The 2 are "Select and copy with your tmux vi keys" and "Search the history" (lines 100, 101), both through `c02`. The middle line believes five stories that nothing backs, and corrects only what was read. The script's "steps" view looks for tmux alone, so it does not count the `crc32` case of `v03`. Speed (line 271) has no workflow, but its `make bench` measures against tmux, by the page's account.

## What Real: and You: add

- Of the 156, 36 rows also have "Real:" and 28 have "You" in some form. 101 have neither.
- They tell of a try by hand. That is evidence of another kind: nobody can run it again, it has no expected answer, and it may be older than the code. "Real: not yet" and "You: \"actually not good\"" count as yes for a script that only looks for the word.

## Where page and ref disagree

- **Ref says more than the page.** 19 rows name a workflow with an outside label and have neither "Real:" nor "You". 4 rows say "Fakes only" and name one (lines 87, 104, 117, 118). For 87, 104 and 118 the page is right and the `tmux` label is wrong. Line 117 is `a11`: the wish is the owner's and the agent is a fake, so both are true.
- **Page says more than the ref.** Line 86 says `d23`'s behaviour was the same as in Ghostty and tmux "cell for cell". `d23` says `own` and has no such comparison. By the labels, 28 rows with only `own` workflows have a "Real:".

## What a script could check about a ref line

- **Can:** a label that names a program needs a step that asks it and a step that compares with its answer. This rule alone finds all 21. The other way round, such a step under `own` is an error (none found for tmux).
- **Can:** a recording needs a file that exists, with date and version. A specification needs an address and a section. An owner's word needs a date and a quote.
- **Cannot:** whether the owner said it, whether the recording is real, or whether a number in the file was once copied from tmux.

## What the design should take

1. Keep two things apart: what the label **claims** and what the tool can **see**. Report both numbers, and lead with the seen one.
2. A claim that nothing backs counts as agent's own. That is the default the research page already gives.
3. Split "modelled on tmux" from "compared with tmux". One word for both is how 21 labels went wrong.
4. Keep "Real:" and "You:" as notes on an intent. Do not let them change the kind of its proof.
5. In our own repository, make the comparison visible in the check, so that a script can see it.

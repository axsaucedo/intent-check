"""Writes BREAKS.md from tmp/log/*.json, tmp/breaks.py and tmp/log/proof.txt."""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from breaks import B

SRC = HERE.parent / "src"
SAY = {
    "1a": "`let (behind, ahead) =` became `let (ahead, behind) =`: the two numbers are swapped",
    "1b": "the line `b'u' => s.changed.push(name(11)),` is gone: a file in conflict is not counted as changed",
    "2a": "`*behind == 0 && at.tree != main_at.tree` became `*behind == 0 \\|\\| …`: a squashed branch is open once main has moved on",
    "2b": "`if contains(o, l) => vec![o.clone()]` became `vec![l.clone()]`: with origin ahead, the older local main is asked",
    "3a": "`stops()` lost `Outcome::Diverged`: `new` goes on from a main that has diverged",
    "3b": "`repo.path.join(\".github/worktrees\")` became `from.join(…)`: the worktree goes below the folder that one stands in",
    "5a": "`\\|\\| e[0] == b'S'` is gone: skip-worktree files are not named",
    "5b": "`--branches`, `--tags` became `--tags`, `--branches`: the `--exclude` before them no longer applies to the branches, so commits of the branch are not named",
    "6a": "`.filter(… f.finished)` became `f.finished && f.blockers.is_empty()`: finished ones that something blocks are not shown",
    "6b": "`blockers.is_empty() && args.yes` became `\\|\\| args.yes`: removes without `--yes`",
    "7a": "`facts::size(&t.path, …)` became `&r.path`: each worktree shows the size of its repository",
    "7b": "`bytes as f64 / 1024.0` became `bytes as f64`: sizes in the text are 1024 times too large",
    "10a": "`-p onto -p tip` became `-p tip -p onto`: the parents of the merge commit are swapped",
    "10b": "`Mode::Plain` became `Mode::Clean` in the removal after the merge: a worktree whose HEAD moved in the last day stays",
    "11a": "`holds(&had, &old)` became `holds(&old, &had)`: the reflog of the branch does not come back",
    "11b": "`&note.tip` became `&note.head`: the branch comes back at the commit of HEAD, which differs during a rebase",
    "12a": "the base is the tip of main (`main.tips.first()`) and not the merge base",
    "12b": "`[known(…), new(…)].concat()` became `known(…)`: untracked files are missing from `--patch`",
    "13a": "the `if args.json` branch of `shell` is gone: it always prints the text",
    "13b": "`return Ok(());` after the JSON of `restore` is gone: the text follows the JSON",
    "17a": "`other && (in_bin \\|\\| attach)` became `other && in_bin && attach`: a branch in the way is passed over when HEAD was not on it",
    "17b": "`to.symlink_metadata().is_ok()` became `to.exists()`: a dangling link at the path is not seen before the branch is made",
    "18a": "added after the merge of `land`: `git push --quiet origin main`",
    "18b": "added where main is ahead of origin: `git push --quiet origin main`",
    "19a": "`--no-prune` is gone from `FETCH`",
    "19b": "`--no-prune --no-prune-tags` became `-c fetch.prune=false` in `FETCH`, which `remote.origin.prune` overrides",
    "20a": "`if code == 1` became `if code > 1`: a conflict is not taken for one, and the merge is committed",
    "20b": "`advance(…)` is called before `merge(…)`: main moves to origin's before the conflict is found",
}
TERMINAL = "out of pty devices"


def why(text):
    text = " ".join(text.split())
    return "terminal" if TERMINAL in text else "`ps`" if "/bin/ps" in text else "disk image" if "hdiutil" in text else text[:150]


base = json.loads((HERE / "log/base.json").read_text())
proofs = (HERE / "log/proof.txt").read_text() if (HERE / "log/proof.txt").exists() else ""
rows, missed, used = [], [], set()
for k, edits in B.items():
    f = HERE / f"log/{k}.json"
    if not f.exists():
        rows.append(f"| {re.match(r'[0-9]+', k)[0]} | {k}: {SAY[k]} | not run | not known | |")
        continue
    got = json.loads(f.read_text())
    used |= set(got)
    at = []
    for name, old, _ in edits:
        s = (SRC / name).read_text()
        i = s.index(old)
        old = old[: len(old) - len(old.lstrip("\n"))] + old
        at.append(f"`src/{name}:{s[:i].count(chr(10)) + 1}`")
    count = [n for n in got if base[n][0]]
    out = [n for n in got if not base[n][0]]
    by = [n for n in count if not got[n][0]]
    if not by:
        missed.append(k)
    ran = ", ".join(f"`{n}`" for n in count) + (f". Do not count: {', '.join(f'`{n}`' for n in out)}" if out else "")
    rows.append(f"| {re.match(r'[0-9]+', k)[0]} | {k}, {', '.join(at)}: {SAY[k]} | {ran} | {'noticed' if by else 'not noticed'} | {', '.join(f'`{n}`' for n in by)} |")

n = sum("| noticed |" in r for r in rows)
text = f"""# Breaks

{len(B)} breaks, two for each of 14 entries of `INTENT.md`. {n} were noticed, {sum('| not noticed |' in r for r in rows)} were not. Each break was chosen from the entry and `src/` before `check/` was read, put alone into a copy, and built.

"Noticed" means that at least one check fails with the break and passes without it. "Do not count" are checks that were run too, but that fail here without the break as well.

| Entry | What was broken | Checks that were run | Noticed | By which check |
|---|---|---|---|---|
""" + "\n".join(rows) + "\n\n## Checks that fail here without a break\n\n| Check | Why |\n|---|---|\n"
text += "".join(f"| `{c}` | {why(base[c][1])} |\n" for c in base if not base[c][0] and c in used)
text += """
## How it was run

- The unbroken program was built from `src/` and ran all the checks named here first. A check that failed with a break was run again at once with the unbroken program, and counts only if it passed then.
- Each run used a new copy of the project below `tmp/`, with `check/` as it is. In a copy that was already there when a command began, the sandbox refused writes to `.git/hooks` and `.git/config`, so there the checks could not make their repositories. Results from such runs were thrown away.
- `src/` and `check/` in this folder were not changed.
"""
notes = HERE / "log/notes.md"
text += notes.read_text() if notes.exists() else ""
text += "\n## The breaks that were not noticed\n\nWhat a script of our own (`tmp/proof.py`) saw in one small situation, with the program without the break and with it.\n"
for k in missed:
    m = re.search(rf"^== {k}\n((?:  .*\n)+)", proofs, re.M)
    text += f"\n{k}:\n\n```\n{m[1] if m else 'no proof yet' + chr(10)}```\n"
(HERE.parent / "BREAKS.md").write_text(text)
print(n, "noticed; not noticed:", missed, "; no proof:", [k for k in missed if f"== {k}\n" not in proofs])

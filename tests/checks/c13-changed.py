# ref: program doorstop
# Feature 9: whose text changed since somebody looked at the proof. Doorstop stores a stamp of each text and calls the link to it
# suspect when the text is another one. Every intent has one test here, so a suspect link names one intent. See known.md.
import random
import re
import sys
from collections import Counter

from helpers import HEAD, TESTS, ask, finish, project, same, write
from references import ask_doorstop

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20261227
rng = random.Random(seed)
SIZE = 12  # intents in one Doorstop project
EDITS = {
    "a word": lambda what, how: (what.replace("folder", "place"), how),
    "one letter's case": lambda what, how: (what.replace("Open", "open"), how),
    "a second space": lambda what, how: (what.replace("a tab", "a  tab"), how),
    "a full stop": lambda what, how: (what.removesuffix("."), how),
    "an accent": lambda what, how: (what.replace("café", "cafe"), how),
    "how alone": lambda what, how: (what, how + " or `C-c`"),
    "a word goes from the text to how": lambda what, how: (what.removesuffix(" now."), "now. " + how),
    "a pipe": lambda what, how: (what, how.replace("C-a", "C-a \\|")),
    "the proof alone": None,
    "nothing": None,
}
REAL = [e for e in EDITS if EDITS[e]]


# The texts of each step go to Doorstop as one text of two lines. The proof is the other item, so its change is a change there.
def run_doorstop(first, steps, folder):
    parts = [range(n, min(n + SIZE, len(first))) for n in range(0, len(first), SIZE)]
    projects = [{
        "up": {str(n): "\n".join(first[n]) for n in part}, "down": {str(n): [str(n)] for n in part},
        "steps": [{"up": {str(n): "\n".join(t) for n, t in texts.items() if n in part},
                   "down": {str(n): f"Another proof {k}." for n in proofs if n in part}, "look": [str(n) for n in looks if n in part]}
                  for k, (texts, proofs, looks) in enumerate(steps)],
    } for part in parts]
    suspects = [set() for _ in steps]
    for answer in ask_doorstop(projects, folder):
        assert not answer["issues"], f"Doorstop: findings before any change: {answer['issues'][:3]}"
        for k, issues in enumerate(answer["later"]):
            for issue in issues:
                found = re.fullmatch(r"DOWN: DOWN-(\d+): suspect link: UP-(\d+)|(?:UP|DOWN): (?:UP|DOWN)-\d+: unreviewed changes", issue)
                assert found and found[1] == found[2], f"Doorstop: a finding nobody planned: {issue}"
                if found[1]:
                    suspects[k].add(int(found[1]))
    return suspects


count = 120
first = {n: (f"Open a tab in folder {n}, in a café, now.", f"`C-a {n}`") for n in range(count)}
kinds = {n: [*EDITS][n % len(EDITS)] for n in range(count)}
edited = {n: EDITS[k](*first[n]) for n, k in kinds.items() if k in REAL}
assert all(edited[n] != first[n] for n in edited), "an edit changes nothing"
looks = {n for n in edited if rng.random() < 0.5}
back = {n for n in edited if rng.random() < 0.4}
fresh = {n: (first[n][0] + " Again.", first[n][1]) for n in range(count) if n not in back and rng.random() < 0.3}
# Edits, then somebody looks at half of them again, then some texts go back to what they were and others change once more.
steps = [
    (edited, {n for n, k in kinds.items() if k == "the proof alone"}, set()),
    ({}, set(), looks),
    ({n: first[n] for n in back} | fresh, set(), set()),
    ({}, set(), {n for n in back | fresh.keys() if n % 2}),
]
print(f"seed {seed}, {count} intents: {dict(Counter(kinds.values()))}")
print(f"looked at again {len(looks)}, back to the old text {len(back)}, changed once more {len(fresh)}")

folder = project("changed", {f"{TESTS}{letter}{n}.wf": "ref: own\n" for letter in "de" for n in range(count)})
suspects = run_doorstop(first, steps, folder / "reference")
assert back & looks and back - looks, "a text that goes back must be there with and without a look between"
expected = set(edited)
same("Doorstop against the plan, after the edits", suspects[0], expected)
same("Doorstop against the plan, after a second look", suspects[1], expected - looks)
if suspects[0] != expected or suspects[1] != expected - looks:
    finish()
print("the reference agrees with the plan")

now, proof = dict(first), {n: f"`d{n}`" for n in range(count)}


def save():
    rows = "".join(f"| t-{n + 1} | {what} | {how} | {proof[n]} |\n" for n, (what, how) in now.items())
    write(folder, {"intents.md": f"## Tabs\n\n{HEAD}{rows}"})


def changed(*args):
    return {int(i["id"][2:]) - 1 for i in ask(folder, "list", "--changed", *args)["intents"]}


save()
same("nothing changed before somebody looked", changed(), set())
ask(folder, "looked", *[f"t-{n + 1}" for n in range(count)])
same("nothing changed right after a look", changed(), set())
for number, ((texts, proofs, look), suspect) in enumerate(zip(steps, suspects, strict=True), 1):
    now |= texts
    proof |= {n: f"`e{n}`. Real: tried." for n in proofs}
    save()
    if look:
        ask(folder, "looked", *[f"t-{n + 1}" for n in sorted(look)])
    found = changed()
    same(f"step {number}: list --changed against Doorstop, by the kind of the edit",
         sorted((n, kinds[n]) for n in found ^ suspect), [])
    states = {i["id"]: i["looked"] for i in ask(folder, "list")["intents"]}
    same(f"step {number}: looked in list", states, {f"t-{n + 1}": "changed" if n in suspect else "current" for n in range(count)})
finish()

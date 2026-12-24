"""Spike 4: what each ref line claims, what a script can see of it, and the join with the page.

Usage: refs.py kinds | sample | join
"""
import random
import re
import sys
from collections import Counter

from page import files, names, rows

SEED = 20261224


def ref(path):
    return re.search(r"^ref: (.*)$", path.read_text(), re.M)[1]


def claimed(value):
    """The kind a ref line claims. The four free-text values were read by hand and need these words."""
    if value == "own":
        return "agent's own"
    if value == "tmux" or value.startswith("the real "):
        return "real program"
    if value.startswith("the log of "):
        return "recording"
    if value.startswith("the owner"):
        return "owner's word"
    return "none"


def steps(path):
    return [l for l in path.read_text().split("\n") if l and not l.startswith(("#", "ref:"))]


def seen(path):
    """What the steps show: only tmuxcopy asks tmux, and only =$T compares with what it said."""
    body = "\n".join(steps(path))
    return "real program" if re.search(r"^tmuxcopy ", body, re.M) and "=$T" in body else "agent's own"


def kinds():
    known = files()
    print(Counter(ref(p) for p in known.values()))
    print("claimed:", Counter(claimed(ref(p)) for p in known.values()))
    print("seen in the steps:", Counter(seen(p) for p in known.values()))
    tmux = {n: p for n, p in known.items() if ref(p) == "tmux"}
    comment = {n: "\n".join(l for l in p.read_text().split("\n") if l.startswith("#")) for n, p in tmux.items()}
    print("ref tmux", len(tmux), "and compares with it", [n for n, p in tmux.items() if seen(p) == "real program"])
    print("ref tmux, and no comment names tmux", [n for n in tmux if "tmux" not in comment[n]])
    print("ref own, and compares with tmux", [n for n, p in known.items() if ref(p) == "own" and seen(p) == "real program"])


def sample():
    own = sorted(n for n, p in files().items() if ref(p) == "own")
    print(" ".join(sorted(random.Random(SEED).sample(own, 20))))


def join():
    known, all_rows = files(), rows()

    def report(title, kind_of):
        per_row = [Counter(kind_of(n) for n in names(r["proof"])) for r in all_rows]
        only_own = [r for r, k in zip(all_rows, per_row) if set(k) == {"agent's own"}]
        some = [r for r, k in zip(all_rows, per_row) if set(k) - {"agent's own"}]
        real = [r for r in only_own if "Real:" in r["proof"]]
        you = [r for r in only_own if re.search(r"\bYou\b", r["proof"])]
        neither = [r for r in only_own if r not in real and r not in you]
        print(f"{title}: only agent's own {len(only_own)}, some outside kind {len(some)}, no workflow {sum(not k for k in per_row)}")
        print(f"  of the only own: page adds Real: {len(real)}, You {len(you)}, neither {len(neither)}")

    report("as the ref lines claim", lambda n: claimed(ref(known[n])))
    report("as the steps show", lambda n: seen(known[n]))
    # Read by hand: these five state where the answer came from, although no step compares with it.
    told = {"a08": "recording", "a11": "owner's word", "q09": "owner's word", "r06": "real program", "r07": "real program"}
    report("as read by hand", lambda n: told.get(n) or seen(known[n]))
    outside = [r for r in all_rows if any(claimed(ref(known[n])) != "agent's own" for n in names(r["proof"]))]
    plain = [r["line"] for r in outside if not re.search(r"Real:|\bYou\b", r["proof"])]
    print("ref claims an outside kind, page says neither Real: nor You:", len(plain), plain)
    print("  and the page says Fakes only:", [r["line"] for r in outside if "Fakes only" in r["proof"]])


if __name__ == "__main__":
    {"kinds": kinds, "sample": sample, "join": join}[sys.argv[1]]()

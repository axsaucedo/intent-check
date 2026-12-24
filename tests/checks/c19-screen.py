# ref: own
# ADR-003: what stands on the screen in the end. Every word of the answer is there, no line is wider than the window, the motion is
# short and leaves nothing behind, also after a test that fails and after ctrl-c.
import re
import shutil
import time
from collections import Counter

from helpers import ROOT, TESTS, ask, finish, project, run, same, write
from terminal import MARKS, Screen, on_terminal, small_project, without_escapes

NEON, PINK = (184, 44, 255), (255, 94, 135)
TURNING = "◐◓◑◒"
# Marks, frames, the bar and code marks may be drawn in other ways, so they are no words.
DRAWING = re.compile(f"[{MARKS}{chr(0x2500)}-{chr(0x259F)}`]")


def words(text):
    return [w for w in (word.strip(",:;.()") for word in DRAWING.sub(" ", text).split()) if w]


# The first word that is not there in its order.
def missing(wanted, there):
    there = iter(there)
    return next((word for word in wanted if word not in there), None)


# What holds after every command that ends by itself or by ctrl-c.
def left_well(what, screen):
    same(f"{what}: the cursor is shown", screen.cursor, True)
    same(f"{what}: colours and styles are reset", screen.pen, {"fg": None, "bg": None, "style": frozenset()})
    same(f"{what}: long lines wrap again", screen.wrap, True)
    same(f"{what}: a mark still turns", [c for line in screen.lines() for c in line if c in TURNING], [])
    same(f"{what}: escapes this check does not know", screen.unknown, set())


def shown(folder, *args, columns=100, exit=0):
    what = f"intents {' '.join(args)} in {folder.name} at {columns}"
    drawn = on_terminal(folder, *args, columns=columns)
    screen = Screen(drawn.text, columns)
    lines = screen.lines()
    same(f"{what}: exit", drawn.exit, exit)
    left_well(what, screen)
    same(f"{what}: ends at the start of a line", screen.x, 0)
    same(f"{what}: lines wider than the window", screen.wrapped[:3], [])
    same(f"{what}: lines without a blank at the left", [line for line in lines if line and line[0] != " "][:3], [])
    same(f"{what}: two blank lines together", any(not a and not b for a, b in zip(lines, lines[1:], strict=False)), False)
    return [word for line in lines for word in words(line)]


# The part of an item goes from its id to the next one's. In it are the words of each of its facts, in order.
def items(what, there, wanted):
    starts, at = [], 0
    for key, _ in wanted:
        while at < len(there) and there[at] != key:
            at += 1
        starts.append(at)
        at += 1
    gone = [key for (key, _), start in zip(wanted, starts, strict=True) if start >= len(there)]
    same(f"{what}: names that are not there whole, or not in order", gone[:5], [])
    lost = [(key, name, word) for (key, facts), start, end in zip(wanted, starts, [*starts[1:], len(there)], strict=True)
            for name, text in facts.items() if (word := missing(words(text), there[start:end])) is not None]
    same(f"{what}: words that are lost, {len(lost)} in all", lost[:5], [])


def intents_of(answer):
    return [(i["id"], {"text": i["what"], "how": i["how"], "proof": i["proof"], "verdict": i["proved_by"], "tests": " ".join(i["tests"])})
            for i in answer["intents"]]


def tests_of(answer):
    return [(t["name"], {"path": t["path"], "ref": t["ref"] or "", "claim": t["claims"], "verdict": t["verdict"], "why": t["why"],
                         "intents": " ".join(t["intents"])}) for t in answer["tests"]]


folder = small_project("screen")
real = project("screen-real", {})
shutil.copytree(ROOT / "tests/real/tests", real / "tests")
shutil.copytree(ROOT / "tests/real/adrs", real / "adrs")
ask(real, "load", "adrs/features.md")
for columns in (60, 120):
    for where in (folder, real):
        items(f"list in {where.name} at {columns}", shown(where, "list", columns=columns), intents_of(ask(where, "list")))
        items(f"tests in {where.name} at {columns}", shown(where, "tests", columns=columns), tests_of(ask(where, "tests")))
    report, there = ask(folder), shown(folder, columns=columns)
    for verdict in ("outside", "own", "nothing"):
        same(f"counts at {columns}: {verdict}", {verdict, str(report["summary"][verdict])} - set(there), set())
    # Plain output leaves out a kind that no test claims.
    for kind, count in ((k, n) for k, n in report["claims"].items() if n["tests"]):
        same(f"counts at {columns}: {kind}", missing([kind, str(count["tests"]), str(count["backed"])], there), None)
    mistakes = ask(folder, "check", exit=1)["mistakes"]
    items(f"check at {columns}", shown(folder, "check", columns=columns, exit=1),
          [(f"{m['path']}:{m['line']}", {"kind": m["kind"], "message": m["message"]}) for m in mistakes])
    commit = ask(folder, "commits", "HEAD")["commits"][0]
    facts = {k: " ".join(v) if isinstance(v, list) else v for k, v in commit.items() if k != "sha"}
    items(f"commits at {columns}", shown(folder, "commits", "HEAD", columns=columns), [(commit["sha"], facts)])
    best = ask(folder, "finding", "close the pane")["candidates"][0]
    facts = {"text": best["what"], "score": f"{best['score']:.2f}", "words": " ".join(best["words"])}
    items(f"finding at {columns}", shown(folder, "finding", "close the pane", columns=columns), [(best["id"], facts)])
same("finding: none is a word", "none" in shown(folder, "finding", "nobody knows"), True)

# Each state of a look is a word or a mark.
MARK = {"never": "○", "changed": "▲", "current": "●"}
ask(folder, "looked", "tabs-1", "tabs-3")
write(folder, {"intents.md": (folder / "intents.md").read_text().replace("Close a pane.", "Close a pane or a tab.")})
for item in ask(folder, "list", "tabs-1", "tabs-2", "tabs-3")["intents"]:
    text, look = "\n".join(Screen(on_terminal(folder, "list", item["id"]).text, 100).lines()), item["looked"]
    same(f"list {item['id']}: says {look}, in a word or a mark", look in words(text) or MARK[look] in text, True)

# The page is the same, letter for letter. Its lines may be wider than the window, since they are the page's.
for args in (("print",), ("print", "--plain")):
    drawn = on_terminal(folder, *args, columns=60)
    same(f"intents {' '.join(args)}: without its escapes", without_escapes(drawn.text), run(folder, *args).stdout)
    left_well(f"intents {' '.join(args)}", Screen(drawn.text, 60))

# The bar fills once. The pictures are counted, since the clock says little on a busy machine: 200 ms has 12 of them at 60 a second,
# and twice that is let through. The clock only finds a command that sleeps, by the quickest of three.
drawn = [on_terminal(folder) for _ in range(3)]
for number, one in enumerate(drawn):
    pictures = Screen(one.text, 100).frames
    # The grey of the last part may also be the empty part, so only the two others count.
    shapes = [[[c[1:] for c in row.values() if not c[0].isalnum()] for row in picture] for picture in pictures]
    filled = [max((sum(NEON in c or PINK in c for c in row) for row in picture), default=0) for picture in shapes]
    same(f"run {number}: the bar is drawn in 2 to 24 pictures, not {len(filled)}", 2 <= len(filled) <= 24, True)
    same(f"run {number}: the bar grows and never shrinks", filled == sorted(filled) and filled[:1] != filled[-1:], True)
plain = []
for _ in range(3):
    start = time.monotonic()
    run(folder)
    plain.append(time.monotonic() - start)
extra = min(d.seconds for d in drawn) - min(plain)
same(f"the look takes {extra:.2f} s more than plain, and 0.2 is the rule", extra < 1, True)

# prove with everything on one terminal. The first test takes a while, and the last leaves its own colour on and the cursor hidden.
write(folder, {
    f"{TESTS}d01-asks-the-real-program.wf": "# ref: tmux\ntmuxcopy() { sleep 1.2; echo hello from d01; }\ntmuxcopy\n",
    f"{TESTS}d02-the-answer-is-our-own.wf": "# ref: own\nprintf '\\033[31m\\033[?25lhello from d02\\n' >&2\nexit 3\n",
})
drawn = on_terminal(folder, "prove", "--all")
screen = Screen(drawn.text, 100)
left_well("prove --all, with a test that fails and leaves its colour on", screen)
same("prove --all: exit", drawn.exit, 1)
text = "\n".join(screen.lines())
same("prove --all: what the tests print is still there", ["hello from d01" in text, "hello from d02" in text], [True, True])
turned = Counter(char for char, _ in screen.glyphs if char in TURNING)
same(f"prove --all: the mark turns while a test runs, {dict(turned)}", len(turned) > 1, True)
for name, mark, word in (("d01", "●", "passed"), ("d02", "✕", "failed")):
    line = next((x for x in screen.lines() if words(x)[:1] == [name]), "")
    same(f"prove --all: {name} has its mark and its word, in {line!r}", (mark in line, word in line), (True, True))
same("prove --all: the exit of the test and the intent without one", missing(["d02", "3", "notifications-12"], words(text)), None)

# Somebody stops it by ctrl-c while a test runs. The terminal is his again, and nothing waits for the test.
before = {t["name"]: t["passed"] for t in ask(folder, "tests")["tests"]}
write(folder, {f"{TESTS}d01-asks-the-real-program.wf": "# ref: own\necho started >&2\nsleep 20\n"})
drawn = on_terminal(folder, "prove", "tabs-2", after="started")
left_well("prove and ctrl-c", Screen(drawn.text, 100))
same("prove and ctrl-c: does not say that all is well", drawn.exit == 0, False)
same("prove and ctrl-c: does not wait for the test", drawn.seconds < 18, True)
same("prove and ctrl-c: the time of the last pass stays", {t["name"]: t["passed"] for t in ask(folder, "tests")["tests"]}, before)
finish()

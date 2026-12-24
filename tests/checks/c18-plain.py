# ref: own
# What is recorded in tests/real/look/plain.json is what this tool itself printed. So it shows that nothing changed, not that it is right.
# ADR-003: plain stays plain. What the tool printed before it had a look is recorded, and every way to ask for plain output still
# gives the same bytes: a pipe, a file, --json on a terminal, NO_COLOR and TERM=dumb.
import json
import subprocess
import sys

from helpers import PATIENCE, ROOT, finish, run, same
from terminal import CLEAN, no_clock, on_terminal, small_project, tell

recorded = json.loads((ROOT / "tests/real/look/plain.json").read_text(encoding="utf-8"))


def pipe(folder, *args):
    done = run(folder, *args)
    return done.returncode, done.stdout, done.stderr


# stderr goes to a file, so that the words of a test under prove do not stand between the lines.
def terminal(**env):
    def call(folder, *args):
        aside = folder.parent / f"{folder.name}-stderr.txt"
        drawn = on_terminal(folder, *args, env=env, apart=aside)
        return drawn.exit, drawn.text, aside.read_text(encoding="utf-8")
    return call


ways = {
    "into a pipe": (pipe, "plain", ()),
    "into a pipe with --json": (pipe, "json", ("--json",)),
    "on a terminal with --json": (terminal(), "json", ("--json",)),
    "on a terminal with NO_COLOR": (terminal(NO_COLOR="1"), "plain", ()),
    "on a terminal with TERM=dumb": (terminal(TERM="dumb"), "plain", ()),
}
for number, (way, (call, which, more)) in enumerate(ways.items()):
    said = tell(small_project(f"plain-{number}"), call, *more)
    for got, want in zip(said, recorded[which], strict=True):
        for part in ("exit", "stdout", "stderr"):
            same(f"intents {' '.join(want['args'])} {way}: {part}", got[part], want[part])
    same(f"{way}: an escape byte", any("\x1b" in s["stdout"] + s["stderr"] for s in said), False)

# A person at a terminal who sends the answer to a file.
folder = small_project("plain-file")
for want in recorded["plain"][:3]:
    with open(folder / "answer.txt", "wb") as answer:
        command = [sys.executable, "-m", "intents.cli", *want["args"]]
        subprocess.run(command, cwd=folder, env=CLEAN | {"TERM": "xterm-256color"}, stdout=answer, timeout=PATIENCE)
    same(f"intents {' '.join(want['args'])} into a file", no_clock((folder / "answer.txt").read_bytes().decode()), want["stdout"])
finish()

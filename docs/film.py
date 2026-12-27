"""Draws docs/demo.svg: the commands of the demo and what they really print, as one animated picture.

python3 docs/film.py, or make film. The commands run in a copy of demo/ in a temporary folder, with sh.
Nothing is written by hand but the labels, so the film cannot show what the demo does not do.
"""
import html
import os
import shutil
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = [
    ("five promises", "cat INTENT.md"),
    ("and all four tests pass", "python3 -m unittest"),
    ("two notes", "python3 jot.py add buy milk"),
    ("two notes", "python3 jot.py add call the bank"),
    ("the README says: oldest first. Nothing changes", "python3 jot.py list --oldest"),
    ("promise 3: delete asks first. It does not", "python3 jot.py delete 1"),
    ("promise 3: delete asks first. It does not", "python3 jot.py list"),
    ("promise 5: a command that fails leaves the notes", "python3 jot.py export jot.json 2>&1 | tail -1"),
    ("promise 5: the notes file is empty now", "wc -c jot.json"),
]
COLUMNS, ROWS, CW, CH = 78, 22, 8.4, 19
INK, DIM, PURPLE, PINK, BACK = "#e8e6ee", "#9a97a6", "#b84df5", "#f0508c", "#16121f"

shots, lines = [], []


def shot(label, seconds):
    shots.append((tuple(lines[-ROWS:]), label, seconds))


with tempfile.TemporaryDirectory() as folder:
    copy = shutil.copytree(os.path.join(ROOT, "demo"), os.path.join(folder, "demo"), ignore=shutil.ignore_patterns("__pycache__", "jot.json", "INTENT-REPORT*"))
    env = {"PATH": os.environ["PATH"], "LC_ALL": "C"}
    for label, command in STORY:
        for end in [*range(0, len(command), 4), len(command)]:
            lines.append(("typed", command[:end]))
            shot(label, 0.12)
            lines.pop()
        lines.append(("typed", command))
        got = subprocess.run(command, shell=True, cwd=copy, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
        lines.extend(("said", line[:COLUMNS]) for line in got.rstrip("\n").split("\n") if got.strip())
        lines.append(("said", ""))
        shot(label, 2.2)
shots[-1] = (*shots[-1][:2], 5)


def row(kind, text):
    if kind == "typed":
        return '<tspan fill="%s">$ </tspan><tspan fill="%s" font-weight="bold">%s</tspan>' % (PURPLE, INK, html.escape(text))
    return '<tspan fill="%s">%s</tspan>' % (DIM, html.escape(text))


ids = {}
for screen, _, _ in shots:
    for line in screen:
        ids.setdefault(line, len(ids))
width, height = COLUMNS * CW + 32, ROWS * CH + 58
total, at = sum(s[2] for s in shots), 0
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="14">' % (width, height, width, height)]
out.append('<rect width="100%%" height="100%%" rx="8" fill="%s"/>' % BACK)
out.append("<defs>%s</defs>" % "".join('<text id="r%d" xml:space="preserve">%s</text>' % (n, row(*line)) for line, n in ids.items()))
for n, (screen, label, seconds) in enumerate(shots):
    a, b = at / total, (at + seconds) / total
    at += seconds
    last = n == len(shots) - 1
    values, times = ("visible;hidden", "0;%.4f" % b) if n == 0 else ("hidden;visible", "0;%.4f" % a) if last else ("hidden;visible;hidden", "0;%.4f;%.4f" % (a, b))
    # Without animation the last screen stays.
    out.append('<g visibility="%s"><animate attributeName="visibility" values="%s" keyTimes="%s" dur="%.2fs" calcMode="discrete" repeatCount="indefinite"/>' % ("visible" if last else "hidden", values, times, total))
    out.extend('<use href="#r%d" x="16" y="%d"/>' % (ids[line], 28 + y * CH) for y, line in enumerate(screen))
    out.append('<text x="%d" y="%d" fill="%s" text-anchor="end">%s</text></g>' % (width - 16, height - 16, PINK, html.escape(label)))
out.append("</svg>")
with open(os.path.join(ROOT, "docs", "demo.svg"), "w") as f:
    f.write("".join(out) + "\n")
print("docs/demo.svg: %d screens, %.0f seconds" % (len(shots), total))

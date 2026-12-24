# ref: own
# What a person sees in a real pseudo terminal, wide and narrow. The kernel gives the terminal, ADR-003 gives the expected answers.
import os
import re
import time

from common import HEAD, Project, done, expect, wrong
from terminal import STYLE, Screen, cells, size, terminal

NEON, GROUND, BLUE, PINK = (184, 44, 255), (55, 13, 77), (0, 176, 255), (255, 94, 135)
TEXT, DIM, LINES = (230, 230, 230), (150, 150, 150), (88, 88, 92)
GREEN, RED, RUNNING, AMBER = (41, 201, 121), (255, 92, 92), (79, 163, 255), (251, 183, 41)
PALETTE = {NEON, GROUND, BLUE, PINK, TEXT, DIM, LINES, GREEN, RED, RUNNING, AMBER}
LONG = "Donaudampfschifffahrtselektrizitätenhauptbetriebswerkbauunterbeamtengesellschaft"
WORDS = ("Open the door early in the morning, 打開店門 歡迎光臨 請進請坐 🙂 🙂🙂 so that people who are up before the sun "
         "can come in and buy bread.")

p = Project()
ROW = "| shop-{} | {} | `shop {}` | {} |\n"
p.write("intents.md", "# Shop\n\nText with a tab\there.  \n\n## Shop\n\n" + HEAD
        + ROW.format(1, WORDS, "open", "`t01`") + ROW.format(2, "Sell bread.", "sell", "`t02`")
        + ROW.format(3, f"Join the {LONG} now.", "join", "`t02`") + ROW.format(4, "Sell tea.", "tea", "`t03`")
        + ROW.format(5, "Sell hope.", "hope", "None.") + ROW.format(6, "Lose a link.", "x", "`t09`"))
p.write("data/real.txt", "x\n")
p.write("tests/t01-door.sh", "# ref: recording data/real.txt\ncat data/real.txt\n")
p.write("tests/t02-bread.sh", "# ref: own\nexit 3\n")
p.write("tests/t03-tea.sh", "# ref: own\ntrue\n")
sha = p.commit("feat: a shop\n\nIntent: shop-1")


def show(*args, code=0, cols=100, rows=200, **more):
    ran = terminal(p, *args, cols=cols, rows=rows, **more)
    screen, name = Screen(ran.raw, cols, rows), f"{args} at {cols} columns"
    expect(f"{name} exits as it does in a pipe", ran.code, code)
    # ADR-003: "What the tool prints for a person has the look of phactory". "Neon is exactly (184, 44, 255) for what glows".
    expect(f"{name} glows", NEON in screen.used, True)
    # ADR-003: "as 24 bit colours", "Other colours are phactory's".
    expect(f"{name} has no other colour", screen.used - PALETTE, set())
    # ADR-003: "when a command is done nothing is left running". A hidden cursor or a colour would stay in the person's shell.
    expect(f"{name} leaves the terminal as it was", (screen.clean(), screen.odd), (True, []))
    expect(f"{name} ends on a line of its own", (screen.x, screen.lines()[-1]), (0, ""))
    return ran, screen


def spaced(name, screen):
    lines = screen.lines()
    # ADR-003: "one blank column at the left".
    expect(f"{name}: the left column is blank", [t for t in lines if t[:1].strip()], [])
    # ADR-003: "one blank line between parts, none doubled".
    body = lines[:-1]
    expect(f"{name}: no blank line is doubled", [n for n in range(1, len(body)) if not body[n - 1] + body[n]], [])
    # ADR-003: "Text wraps at the width of the terminal".
    expect(f"{name}: the terminal has to fold nothing", screen.folded, 0)


def bars(screen):
    # The bar is a run of one sign in a colour. Its sign is not promised, so a coloured space counts too.
    found = []
    for line in screen.grid:
        runs, before = [], None
        for char, fg, bg in line:
            now = (char, bg if char == " " else fg)
            if now == before:
                runs[-1][1] += 1
            else:
                runs.append([now[1], 1, char])
            before = now
        runs = [colour for colour, n, char in runs if n > 2 and colour in (NEON, PINK, LINES) and not char.isalnum()]
        if PINK in runs or NEON in runs:
            found.append(runs)
    return found


def marked(name, screen, text, mark, colour=None):
    # ADR-003: "● passed, ✕ failed or a mistake, ◐ running, ○ never run or looked at, ▲ changed and waiting for somebody", and
    # "Done is green, an error is red, ... waiting for somebody is amber".
    rows = [r for r, t in zip(screen.grid, screen.lines(), strict=True) if text in t and mark in t]
    expect(f"{name}: {text or 'a row'} has the mark {mark}", bool(rows), True)
    if rows and colour:
        expect(f"{name}: the mark {mark} has its colour", {fg for char, fg, _ in rows[0] if char == mark}, {colour})


# The counts, and the one bar for the three verdicts.
ran, screen = show()
spaced("the counts", screen)
# ADR-003: "The three verdicts are one bar, one row high: outside in neon, own in hot pink, nothing in the grey of lines".
expect("the three verdicts are one bar", bars(screen), [[NEON, PINK, LINES]])
# ADR-003: "with the numbers in words beside it. A colour is never the only sign."
expect("the numbers are there", [n for n in "6132" if not re.search(rf"\b{n}\b", " ".join(screen.lines()[:12]))], [])

# The words of an intent in a window that is wide or narrow.
for cols in (100, 44, 24):
    ran, screen = show("list", "shop-1", cols=cols)
    spaced(f"an intent at {cols} columns", screen)
    lines = screen.lines()
    # ADR-003: "Text wraps". It is not cut.
    expect(f"no word is lost at {cols} columns", WORDS in " ".join(" ".join(lines).split()), True)
    first = next((n for n, t in enumerate(lines) if "Open the" in t), None)
    last = next((n for n, t in enumerate(lines) if "bread." in t), None)
    if first is None or last is None:
        wrong.append(f"at {cols} columns the text of shop-1 is not found")
        continue
    # ADR-003: text "hangs under itself": the later lines begin where the first one does.
    begins = sum(cells(c) for c in lines[first].split("Open the")[0])
    others = {len(t) - len(t.lstrip()) for t in lines[first + 1:last + 1]}
    expect(f"the text hangs under itself at {cols} columns", others - {begins}, set())
ran, screen = show("list", cols=30)
# The word is longer than the window. How it breaks is not promised, that text wraps and is not cut is.
expect("a very long word is all there", LONG in re.sub(r"\s", "", "".join(screen.lines())), True)
# A terminal without a size, as some build servers give. README: "Listing something is not a failure."
ran = terminal(p, "list", cols=0, rows=0)
expect("a terminal without a size is no reason to fail", (ran.code, "shop-6" in ran.raw), (0, True))

# Text is copied out of the terminal. README: "Print every mistake as path:line: kind: message", and commits "with the whole sha".
ran, screen = show("check", code=1, cols=200)
spaced("check", screen)
marked("check", screen, f"intents.md:{p.line('| shop-6 |')}: unknown-test: ", "✕", RED)
ran, screen = show("commits", "HEAD")
expect("the whole sha is in one piece", any(sha in t for t in screen.lines()), True)

# ADR-003: "intents print on a terminal colours the page and changes none of its characters."
for ask, cols in ((("print",), 100), (("print",), 30), (("print", "--plain"), 60)):
    ran, _ = show(*ask, cols=cols)
    expect(f"{ask} at {cols} columns keeps every character", STYLE.sub("", ran.raw).replace("\r\n", "\n") == p.run(*ask).out, True)

# Marks for what was looked at and what was run.
marked("nobody looked", show("list", "shop-4")[1], "", "○")
ran, screen = show("prove", "shop-1", "shop-2", code=1, err="file")
spaced("prove", screen)
marked("prove", screen, "t01", "●", GREEN)
marked("prove", screen, "t02", "✕", RED)
p.run("looked", "shop-4")
p.change("Sell tea.", "Sell green tea.")
marked("a changed text", show("list", "--changed")[1], "", "▲", AMBER)

# A test that talks a lot, in a small window. README: "What it prints goes to stderr."
p.write("tests/t03-tea.sh", "# ref: own\ni=0\nwhile [ $i -lt 400 ]; do echo \"talk $i\"; i=$((i+1)); done\n")
ran, screen = show("prove", "shop-4", cols=60, rows=12)
marked("after a loud test", screen, "t03", "●", GREEN)
expect("the result is still in the window", any("●" in t for t in screen.lines()[-12:]), True)
# With standard error in a file, the talk is in the file and not on the screen.
ran, screen = show("prove", "shop-4", err="file")
expect("the file has all the talk", [t for t in ran.err.split("\n") if t.startswith("talk")], [f"talk {n}" for n in range(400)])
expect("the screen has none of it", "talk" in ran.raw, False)
marked("standard error in a file", screen, "t03", "●", GREEN)

# A slow test. ADR-003: "While prove runs a test its mark turns", "◐ running".
p.write("tests/t04-slow.sh", "# ref: own\necho $$ > pid\nexec sleep ${SLOW:-60}\n")
p.write("intents.md", p.read() + ROW.format(7, "Wait a while.", "wait", "`t01`, `t04`"))


def running():
    return (p.dir / "pid").exists() and p.read("pid").strip()


def narrower(ran):
    if running():
        size(ran.master, 40, 200)
        return True


ran, screen = show("prove", "shop-7", SLOW="2", err="file", during=narrower)
expect("the mark of a running test is shown", "◐" in ran.raw, True)
expect("and is gone when it is done", "◐" in "".join(screen.lines()), False)
marked("a slow test", screen, "t04", "●", GREEN)
# ADR-003: "Text wraps at the width of the terminal", also when the person makes it narrower meanwhile.
expect("what comes after a resize fits the new width", Screen(ran.raw[ran.resized:], 40).folded, 0)

# The person stops it with ctrl-c while the second test runs.
(p.dir / "pid").unlink()
(p.dir / "intents-state.json").unlink()


def stop(ran):
    if running():
        time.sleep(0.5)
        os.write(ran.master, b"\x03")
        return True


ran = terminal(p, "prove", "shop-7", during=stop)
screen = Screen(ran.raw, 100)
# ADR-003: "when a command is done nothing is left running."
expect("a stopped prove leaves the terminal as it was", (screen.clean(), screen.odd), (True, []))
expect("a stopped prove shows nothing as running", "◐" in "".join(screen.lines()), False)
# README: "It exits with 0 when all is well".
expect("a stopped prove does not say that all is well", ran.code != 0, True)
time.sleep(0.5)
try:
    os.kill(int(running()), 0)
    wrong.append("a stopped prove leaves its test running")
except ProcessLookupError:
    pass
# README: "one that fails changes nothing, but for the tests that had passed before prove was stopped."
passed = {t["name"]: bool(t["passed"]) for t in p.json("tests", "t01", "t04")["tests"]}
expect("what passed before the stop is kept", passed, {"t01": True, "t04": False})
done()

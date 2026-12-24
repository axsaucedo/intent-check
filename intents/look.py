"""How an answer is drawn for a person: plain text, or phactory's purple neon on a terminal (ADR-003).

A command gives its answer once, as items of pieces. A piece is a text and what it is: an id, a verdict, a gap. Plain output is the
texts one after the other. Neon gives each piece its colour and mark, and draws a gap as blank space.
"""
import os
import re
import select
import subprocess
import sys
import time
import unicodedata
from dataclasses import dataclass, field

NEON, DEEP = (184, 44, 255), (55, 13, 77)  # exactly these, or ph's shader does not find them
BLUE, PINK = (0, 176, 255), (255, 94, 135)
TEXT, DIM, LINE = (230, 230, 230), (150, 150, 150), (88, 88, 92)
PASSED, FAILED, RUNNING, CHANGED = (41, 201, 121), (255, 92, 92), (79, 163, 255), (251, 183, 41)
COLOURS = {
    "id": NEON, "heading": NEON, "tile": NEON, "code": BLUE, "text": TEXT, "dim": DIM, "line": LINE,
    "outside": NEON, "own": PINK, "nothing": DIM, "number": TEXT,
    "passed": PASSED, "current": PASSED, "failed": FAILED, "running": RUNNING, "changed": CHANGED, "never": DIM,
}
BOLD = ("id", "heading", "tile")
MARKS = {"passed": "●", "current": "●", "failed": "✕", "changed": "▲", "never": "○"}
TURNING = "◐◓◑◒"
CODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
MOVE = 0.2  # seconds
CLEAR, BACK = "\r\x1b[0m\x1b[K", "\x1b[0m\x1b[?25h"


@dataclass
class Item:
    head: list
    facts: list = field(default_factory=list)  # each a label and its pieces
    indent: int = 4  # of the facts, in plain text


def neon():
    return (sys.stdout.isatty() and "--json" not in sys.argv and not os.environ.get("NO_COLOR")
            and os.environ.get("TERM") != "dumb")


def show(summary, items):
    if neon():
        return show_neon(summary, items)
    print("{intents} intents: {outside} proved by something outside, {own} only by the agent's own answers, {nothing} by nothing"
          .format(**summary))
    for item in items:
        print("".join(text for text, _ in item.head))
        for label, pieces in item.facts:
            print(" " * item.indent + label + ": " + "".join(text for text, _ in pieces))


def show_neon(summary, items):
    columns = window()
    print()
    show_counts(summary, columns)
    # One column for all that is said, right of the widest id and label. What is very wide, such as a sha, does not count.
    keys = [cells(neon_pieces(key)) for key, said in map(split_head, items) if said]
    labels = [len(label) + 2 for item in items for label, _ in item.facts]
    stop = 3 + max([n for n in keys + labels if n <= min(columns // 3, 24)], default=0)
    out, before = [], None
    for item in items:
        # Items of one line stand together. Longer ones have a blank line between them.
        if before is None or before.facts or item.facts:
            out.append("\n")
        before = item
        key, said = split_head(item)
        out.append(row(neon_pieces(key), neon_pieces(said), 1, stop, columns))
        for label, pieces in item.facts:
            out.append(row([(char, "dim") for char in label], neon_pieces(pieces), 3, stop, columns))
    print("".join(out))


def split_head(item):
    at = next((n for n, (_, kind) in enumerate(item.head) if kind == "gap"), len(item.head))
    return item.head[:at], item.head[at + 1:]


def neon_pieces(pieces):
    """The pieces as characters, each with what it is."""
    chars = []
    for text, kind in pieces:
        text = harmless(text)
        if kind == "gap":
            chars += [(" ", "")] * 2
            continue
        if kind in MARKS:
            chars += [(MARKS[kind], kind), (" ", "glue")]
        if kind == "number":
            # Numbers stand below each other.
            chars += [(" ", "glue")] * (3 - len(text))
        at = 0
        for code in CODE.finditer(text) if kind in ("text", "dim") else ():
            # Where code touches other text its marks stay, or only a colour would say where it ends.
            alone = text[:code.start()][-1:] in ("", " ", "(") and re.match(r"[,.;:)]*(\s|$)", text[code.end():])
            chars += [(char, kind) for char in text[at:code.start()]] + [(char, "code") for char in (code[2] if alone else code[0])]
            at = code.end()
        chars += [(char, kind) for char in text[at:]]
    return chars


def harmless(text):
    """What the data says is never a command to the terminal."""
    return re.sub(r"[\x00-\x1f\x7f-\x9f]", lambda char: f"\\x{ord(char[0]):02x}", text)


def cells(chars):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c, _ in chars)


def window():
    return os.get_terminal_size(sys.stdout.fileno()).columns or 80


def row(left, right, x, stop, columns):
    """An id or a label at x, and what is said about it from the column stop on."""
    out = [(" " * x, "")] + wrap(left, x, x + 2, columns)
    if right:
        after = x + cells(left)
        start = stop if after < stop or after + 3 > columns else after + 2
        out += [(" " * (start - after) if start > after else "\n" + " " * stop, ""), *wrap(right, start, stop, columns)]
    return paint(out) + "\n"


def wrap(chars, x, hang, columns):
    """The words from x on, and from hang on in the lines after. A word is only broken when it is wider than the window."""
    words, out = [[]], []
    for char in chars:
        if char[0] == " " and char[1] != "glue":
            words.append([])
        else:
            words[-1].append(char)
    start = True
    for word in words:
        wide = cells(word)
        if not start and x + 1 + wide < columns:
            out.append((" ", ""))
            x += 1
        elif word and x > 1 and not (start and x + wide < columns) and (hang + wide < columns or wide <= len(word)):
            # Not for a long text of wide characters: that has no blanks and may be broken anywhere.
            x = hang if hang + wide < columns else max(1, columns - wide)
            out.append(("\n" + " " * x, ""))
        start = start and not word
        for char in word:
            if x + cells([char]) > columns:
                x = min(hang, columns // 2)
                out.append(("\n" + " " * x, ""))
            out.append(char)
            x += cells([char])
    return out


def paint(chars):
    out, last = [], ""
    for text, kind in chars:
        if kind != last:
            out.append("\x1b[0m" if last else "")
            if kind in COLOURS:
                out.append(("\x1b[1m" if kind in BOLD else "") + colour(38, COLOURS[kind]))
            if kind in ("tile", "ground"):
                out.append(colour(48, DEEP))
        out.append(text)
        last = kind
    return "".join(out) + ("\x1b[0m" if last else "")


def colour(where, rgb):
    return "\x1b[{};2;{};{};{}m".format(where, *rgb)


def show_counts(summary, columns):
    verdicts = {kind: summary[kind] for kind in ("outside", "own", "nothing")}
    total = str(summary["intents"])
    left = [(" ", ""), (" ", "ground"), *((c, "tile") for c in total), (" ", "ground"), *((c, "tile") for c in "intents"), (" ", "ground")]
    right = [piece for kind, n in verdicts.items() for piece in (("  ", ""), (str(n), kind), (" ", ""), (kind, "dim"))]
    room = min(columns - 3 - sum(cells([(c, "") for c in text]) for text, _ in left + right), 60)
    if room < 10:
        # Too narrow for one line, so the words and the bar have lines of their own.
        print(paint([*left, ("\n ", ""), *wrap([(c, k) for text, k in right[1:] for c in text], 1, 1, columns)]))
        left, right, room = [(" ", "")], [], columns - 2
    else:
        left.append(("  ", ""))
    sizes = {kind: max(1, round(room * n / summary["intents"])) if n else 0 for kind, n in verdicts.items()}
    sizes[max(sizes, key=sizes.get)] += (room - sum(sizes.values())) * bool(summary["intents"])
    bar = [("━", "line" if kind == "nothing" else kind) for kind, size in sizes.items() for _ in range(size)]
    start, pictures = time.monotonic(), 12
    try:
        sys.stdout.write("\x1b[?25l")
        for n in range(1, pictures + 1):
            # phactory's own curve: fast, then settling.
            full = round(room * (1 - (1 - n / pictures) ** 4))
            sys.stdout.write("\r" + paint([*left, *bar[:full], ("─" * (room - len(bar[:full])), "line"), *right]))
            sys.stdout.flush()
            time.sleep(max(0, start + MOVE * n / pictures - time.monotonic()))
    finally:
        print(BACK, flush=True)


def show_page(text):
    """The page as it is. Neon colours it and changes no character that is not a command to the terminal."""
    if not neon():
        return sys.stdout.write(text)
    lines, fence = text.split("\n"), False
    for number, line in enumerate(lines):
        below = lines[number + 1] if number + 1 < len(lines) else ""
        end = "\r" * line.endswith("\r") + "\n" * (number + 1 < len(lines))
        mark = line.lstrip().startswith(("```", "~~~"))
        kind = "dim" if fence or mark or DASHES.match(below) else "text"
        fence ^= mark
        pieces = [(line.removesuffix("\r"), kind)]
        if not (fence or mark):
            if line.startswith("#"):
                pieces = [(line.removesuffix("\r"), "heading")]
            elif DASHES.match(line):
                pieces = [(line.removesuffix("\r"), "line")]
            else:
                pieces = [(piece, page_kind(piece, kind, at)) for at, piece in enumerate(PAGE.split(line.removesuffix("\r"))) if piece]
        sys.stdout.write(paint([("\t".join(harmless(part) for part in piece.split("\t")), kind) for piece, kind in pieces]) + end)


DASHES = re.compile(r"\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?\s*$")
# Code marks with what is in them, the pipes of a table, and the id in its first cell.
PAGE = re.compile(r"(`[^`]+`|(?<!\\)\||(?<=^\| )[a-z]+-[0-9]+(?= \|))")


def page_kind(piece, kind, at):
    return kind if at % 2 == 0 else "line" if piece == "|" else "code" if piece[0] == "`" else "id"


def show_help(text):
    if not neon():
        return sys.stdout.write(text)
    print()
    # Newer Pythons colour the help themselves, with the terminal's own colours.
    for line in re.sub(r"\x1b\[[0-9;]*m", "", text).split("\n"):
        parts = re.match(r"(usage:|\S.*:$|  +(?:-[\w-]+(?: [A-Z]+)?(?:, )?)+|  +[a-z]+(?=  |$))?(.*)", line)
        kind = "heading" if line[:1].strip() else "code"
        print(paint([(" ", ""), (parts[1] or "", kind), (parts[2], "text")]))


def run_test(command, folder, name, count):
    """Run one test and return its exit. In neon a mark turns on the last line, and what the test prints goes above it."""
    if not neon():
        return subprocess.run(command, shell=True, cwd=folder, stdin=subprocess.DEVNULL, stdout=sys.stderr).returncode
    # Who sends stderr elsewhere gets there what the test prints, as without the look.
    here = os.path.samestat(os.fstat(sys.stdout.fileno()), os.fstat(sys.stderr.fileno()))
    test = subprocess.Popen(command, shell=True, cwd=folder, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE if here else sys.stderr, stderr=subprocess.STDOUT if here else None)
    start, text, drawn, ended = time.monotonic(), b"", None, False
    line = [(" ", ""), ("", "running"), (" ", ""), (harmless(name), "code"), (" running", "running"), (f"  {count}", "dim")]
    try:
        while not ended:
            # Asked before reading, so that nothing is left behind. Its pipe may stay open in a program it started.
            ended = test.poll() is not None
            if here and select.select([test.stdout], [], [], 0 if ended else 0.05)[0]:
                more = os.read(test.stdout.fileno(), 65536)
                here, text = bool(more), text + more
                ended = ended and not more
            elif not here and not ended:
                time.sleep(0.05)
            whole, text = (text, b"") if ended else (text[:text.rfind(b"\n") + 1], text[text.rfind(b"\n") + 1:])
            turn = int((time.monotonic() - start) / 0.12) % 4
            if whole or turn != drawn:
                sys.stdout.write(CLEAR + "\x1b[?25l")
                sys.stdout.flush()
                sys.stdout.buffer.write(whole + b"\n" * (not whole.endswith(b"\n") and bool(whole)))
                line[1], drawn = (TURNING[turn], "running"), turn
                sys.stdout.write("\x1b[0m\x1b[?25l" + paint(line))
                sys.stdout.flush()
        return test.returncode
    finally:
        if test.poll() is None:
            test.terminate()
            try:
                test.wait(2)
            except subprocess.TimeoutExpired:
                test.kill()
        print(CLEAR + BACK, end="", flush=True)

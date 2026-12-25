"""Run every command of WALKTHROUGH.md in a real terminal and draw the picture that stands under it.

    python3 docs/walkthrough/render.py

Each ```sh block runs in a new shell that starts in /, as the page promises that it can. What a block prints is read from a
pseudo-terminal with its colours and written as an SVG. So the page and its pictures cannot say different things.
"""
import os
import pty
import re
import struct
import sys
import termios
import time
import unicodedata
from fcntl import ioctl
from pathlib import Path
from xml.sax.saxutils import escape

COLUMNS, MOST_ROWS = 100, 48
GROUND, TEXT = "#17121f", "#e6e6e6"
WIDE, HIGH = 8.4, 19
FONT = "Menlo, 'DejaVu Sans Mono', Consolas, monospace"
STEP = re.compile(r"^```sh\n(.*?)^```\n(?:\s*!\[[^\]]*\]\((docs/walkthrough/[^)]+\.svg)\))?", re.M | re.S)
ROOT = Path(__file__).resolve().parents[2]


def screen(text):
    """What stands on the screen in the end: rows of cells, each a character with its colours. Knows only what the tool sends."""
    rows, x, pen = [[]], 0, (None, None, False)
    for part in re.findall(r"\x1b\[[0-9;?]*[A-Za-z]|.", text, re.S):
        if part.startswith("\x1b["):
            if part[-1] == "K":
                del rows[-1][x:]
            elif part[-1] == "m":
                numbers = [int(n or 0) for n in part[2:-1].split(";")]
                rgb = "#%02x%02x%02x" % tuple(numbers[2:5]) if numbers[0] in (38, 48) else None
                pen = {0: (None, None, False), 1: (pen[0], pen[1], True), 38: (rgb, pen[1], pen[2]), 48: (pen[0], rgb, pen[2])}[numbers[0]]
            elif part not in ("\x1b[?25l", "\x1b[?25h"):
                sys.exit(f"an escape this script does not know: {part!r}")
        elif part == "\r":
            x = 0
        elif part == "\n":
            rows.append([])
        else:
            cells = 2 if unicodedata.east_asian_width(part) in "WF" else 1
            if x + cells > COLUMNS:
                rows.append([])
                x = 0
            row = rows[-1]
            row += [(" ", (None, None, False))] * (x - len(row))
            row[x:x + cells] = [(part, pen)] + [("", pen)] * (cells - 1)
            x += cells
    while rows and not rows[-1]:
        rows.pop()
    while rows and not rows[0]:
        rows.pop(0)
    return rows


def draw(rows):
    width, height = COLUMNS * WIDE + 24, len(rows) * HIGH + 24
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height}" width="{width:g}" height="{height}" '
           f'font-family="{FONT}" font-size="14">', f'<rect width="100%" height="100%" rx="8" fill="{GROUND}"/>']
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            pen, end = row[x][1], x
            line = row[x][0] in ("━", "─")
            while end < len(row) and row[end][1] == pen and (row[end][0] in ("━", "─")) == line:
                end += 1
            text, left, top = "".join(c for c, _ in row[x:end]), 12 + x * WIDE, 12 + y * HIGH
            long = (end - x) * WIDE
            if pen[1]:
                out.append(f'<rect x="{left:g}" y="{top}" width="{long:g}" height="{HIGH}" fill="{pen[1]}"/>')
            if line:
                # A font may leave gaps between these. A terminal does not.
                thick = 3 if text[0] == "━" else 1
                out.append(f'<rect x="{left:g}" y="{top + 9 - thick // 2}" width="{long:g}" height="{thick}" fill="{pen[0] or TEXT}"/>')
            elif text.strip():
                bold = ' font-weight="bold"' if pen[2] else ""
                out.append(f'<text x="{left:g}" y="{top + 14}" textLength="{long:g}" xml:space="preserve" '
                           f'fill="{pen[0] or TEXT}"{bold}>{escape(text)}</text>')
            x = end
    return "\n".join([*out, "</svg>", ""])


def run(block):
    """What the block prints and its exit status."""
    child, terminal = pty.fork()
    if not child:
        os.chdir("/")
        # As in the owner's terminal, also when somebody starts this from a shell without colours.
        os.environ["TERM"] = "xterm-256color"
        os.environ.pop("NO_COLOR", None)
        # The window has its size before the block starts.
        ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", 50, COLUMNS, 0, 0))
        os.execvp("zsh", ["zsh", "-f", "-c", block])
    said = b""
    while True:
        try:
            part = os.read(terminal, 65536)
        except OSError:  # how Linux says that the other end is gone
            part = b""
        if not part:
            break
        said += part
    os.close(terminal)
    return said.decode(), os.waitstatus_to_exitcode(os.waitpid(child, 0)[1])


def main():
    # The last block deletes this folder, and somebody may have a trial of their own in it.
    if (ROOT / "tmp/mine").exists():
        sys.exit(f"{ROOT}/tmp/mine is there. Delete it first if you do not need it.")
    failed = 0
    for number, (block, picture) in enumerate(STEP.findall((ROOT / "WALKTHROUGH.md").read_text()), 1):
        start = time.monotonic()
        said, status = run(block)
        rows = screen(said)
        print(f"{number}: exit {status}, {time.monotonic() - start:.1f} s, {len(rows)} rows: {block.splitlines()[-1]}  {picture}")
        # 1 is an answer of the tool, such as a mistake it found. The page says where to expect it.
        if status not in (0, 1):
            failed += 1
            print("\n".join("".join(c for c, _ in row) for row in rows[-20:]))
        if picture:
            (ROOT / picture).write_text(draw(rows[:MOST_ROWS]))
    return failed


if __name__ == "__main__":
    sys.exit(main())

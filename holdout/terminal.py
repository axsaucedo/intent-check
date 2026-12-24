# A real pseudo terminal for the holdout checks, and a small screen that shows what a person sees at the end.
import fcntl
import os
import pty
import re
import select
import struct
import subprocess
import sys
import termios
import time
import unicodedata

from common import ROOT, wrong

SEQUENCE = re.compile(r"\x1b\[([0-9;:?<=>]*)[ -/]*([@-~])|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][A-Z0-9]|\x1b[^\[\]]")
STYLE = re.compile(r"\x1b\[[0-9;:]*m")
JOINERS = "\N{ZERO WIDTH JOINER}\N{VARIATION SELECTOR-16}"


def size(fd, cols, rows):
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))


class Ran:
    resized = 0


def terminal(p, *args, cols=100, rows=200, out="tty", err="tty", during=None, **extra):
    # during(ran) is called again and again while the tool runs, until it says True. An output that is no tty goes to a file.
    # The look depends on the variables left out here, so the shell that starts the check must not decide them.
    env = {k: v for k, v in os.environ.items() if k not in ("NO_COLOR", "COLUMNS", "LINES")}
    env |= {"PYTHONPATH": str(ROOT), "TERM": "xterm-256color"} | extra
    ran = Ran()
    ran.master, slave = pty.openpty()
    size(ran.master, cols, rows)
    files = {name: open(ROOT / "tmp" / f"{p.dir.name}.{name}", "w+b") for name in ("out", "err")}
    ran.child = subprocess.Popen(
        [sys.executable, "-m", "intents.cli", *args], cwd=p.dir, env=env, stdin=slave, stdout=slave if out == "tty" else files["out"],
        stderr=slave if err == "tty" else files["err"], start_new_session=True,
        # Without a controlling terminal ctrl-c is a letter and no signal.
        preexec_fn=lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0))
    raw, end, quiet = b"", time.time() + 90, False
    while True:
        # A Mac takes the terminal away when the leader of its session ends, and then every read is empty.
        more = os.read(ran.master, 65536) if select.select([ran.master], [], [], 0.05)[0] else b""
        raw += more
        if more:
            quiet = False
        elif ran.child.poll() is not None:
            # One more quiet moment, since the last bytes can come after the end.
            if quiet:
                break
            quiet = True
        if during and during(ran):
            during, ran.resized = None, len(raw.decode(errors="ignore"))
        if time.time() > end:
            wrong.append(f"intents {args} on a terminal does not end in 90 s (suspect on a busy machine)")
            ran.child.kill()
            break
    ran.code = ran.child.wait()
    os.close(slave)
    os.close(ran.master)
    ran.raw = raw.decode(errors="replace")
    for name, handle in files.items():
        handle.seek(0)
        setattr(ran, name, handle.read().decode(errors="replace"))
        handle.close()
        os.unlink(handle.name)
    if "Traceback" in ran.raw + ran.err:
        wrong.append(f"intents {args} on a terminal ends in a crash:\n  {(ran.raw + ran.err)[-500:]}")
    return ran


def cells(char):
    if unicodedata.combining(char) or char in JOINERS:
        return 0
    return 2 if unicodedata.east_asian_width(char) in "WF" else 1


def colours(codes):
    # What a style sequence sets, as (part, colour). A colour that is not 24 bit keeps its code, so that it is in no palette.
    parts, found = [int(c or 0) for c in re.sub(r":2::", ":2:", codes).replace(":", ";").split(";")], []
    while parts:
        code = parts.pop(0)
        if code in (38, 48):
            n = 4 if parts[:1] == [2] else 2
            found.append(("fg" if code == 38 else "bg", tuple(parts[1:4]) if n == 4 else ("256", *parts[1:2])))
            parts = parts[n:]
        elif code == 0:
            found += [("fg", None), ("bg", None), ("more", False)]
        elif code in (39, 49):
            found.append(("fg" if code == 39 else "bg", None))
        elif 30 <= code <= 37 or 90 <= code <= 97:
            found.append(("fg", ("basic", code)))
        elif 40 <= code <= 47 or 100 <= code <= 107:
            found.append(("bg", ("basic", code)))
        elif code < 10:
            found.append(("more", True))
        elif 21 <= code <= 29:
            found.append(("more", False))
    return found


class Screen:
    # Rows of (char, fg, bg). It obeys what a tool that prints lines needs, and notes everything else in odd.
    def __init__(self, text, cols, rows=200):
        self.grid, self.y, self.x, self.cols, self.rows = [[]], 0, 0, cols, rows
        self.style = {"fg": None, "bg": None, "more": False}
        self.hidden, self.used, self.folded, self.odd = False, set(), 0, []
        at = 0
        while at < len(text):
            found = SEQUENCE.match(text, at)
            if found:
                self.obey(found)
                at = found.end()
            else:
                self.put(text[at])
                at += 1

    def move(self, y, x):
        # A cursor cannot go up into what has scrolled away.
        self.y, self.x = max(0, len(self.grid) - self.rows, y), max(0, min(x, self.cols - 1))
        while len(self.grid) <= self.y:
            self.grid.append([])

    def put(self, char):
        if char == "\n":
            self.move(self.y + 1, self.x)
        elif char == "\r":
            self.x = 0
        elif char == "\b":
            self.x = max(0, self.x - 1)
        elif char == "\t":
            self.x = min(self.cols - 1, self.x // 8 * 8 + 8)
        elif char >= " " and char != "\x7f":
            wide = cells(char)
            if self.x + wide > self.cols:
                # The terminal folds the line itself: the tool has not wrapped it.
                self.folded += 1
                self.move(self.y + 1, 0)
            row = self.grid[self.y]
            row += [(" ", None, None)] * (self.x + wide - len(row))
            for n in range(wide):
                row[self.x + n] = (char if n == 0 else "", self.style["fg"], self.style["bg"])
            self.x += wide

    def obey(self, found):
        codes, end = found[1], found[2]
        n = int(codes) if codes and codes.isdigit() else 0
        row = self.grid[self.y]
        if end == "m":
            for part, value in colours(codes):
                self.style[part] = value
                if part != "more" and value:
                    self.used.add(value)
        elif end in ("A", "F"):
            self.move(self.y - max(n, 1), self.x if end == "A" else 0)
        elif end in ("B", "E"):
            self.move(self.y + max(n, 1), self.x if end == "B" else 0)
        elif end in ("C", "D"):
            self.move(self.y, self.x + (max(n, 1) if end == "C" else -max(n, 1)))
        elif end == "G":
            self.move(self.y, max(n, 1) - 1)
        elif end == "K" or end == "J" and n == 0:
            self.grid[self.y] = row[:self.x] if n == 0 else [(" ", None, None)] * self.x + row[self.x:] if n == 1 else []
            if end == "J":
                del self.grid[self.y + 1:]
        elif codes == "?25":
            self.hidden = end == "l"
        else:
            self.odd.append(found[0])

    def lines(self):
        return ["".join(c for c, _, _ in row).rstrip() for row in self.grid]

    def clean(self):
        return not self.hidden and self.style == {"fg": None, "bg": None, "more": False}

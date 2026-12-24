# A real pseudo terminal for the checks of the look, a small screen that says what ends up on it, and one small project for them.
import fcntl
import os
import pty
import re
import select
import signal
import struct
import sys
import termios
import time
import unicodedata
from dataclasses import dataclass

from helpers import ENV, HEAD, PATIENCE, TESTS, TOML, project, stop, write
from references import run_git

# What the caller's own terminal may say would decide for the tool, so only the window size and TERM do.
CLEAN = {k: v for k, v in ENV.items() if k not in ("NO_COLOR", "FORCE_COLOR", "CLICOLOR", "CLICOLOR_FORCE", "COLUMNS", "LINES")}
MARKS = "●✕◐◓◑◒○▲"
ESCAPE = re.compile(r"\x1b(?:\[([0-?]*)([ -/]*[@-~])|\][^\x07\x1b]*(?:\x07|\x1b\\)|([^\[\]]))")
CTRL_C = b"\x03"


@dataclass
class Drawn:
    exit: int  # below 0 when a signal ended it
    text: str
    seconds: float


# Run the tool with a terminal as its input and output. The words of apart, a path, are for stderr alone.
# When the text in after shows up, somebody types ctrl-c, and the terminal itself makes the signal of it.
def on_terminal(folder, *args, columns=100, env=None, apart=None, after=None):
    start = time.monotonic()
    pid, fd = pty.fork()
    if pid == 0:
        try:
            fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", 50, columns, 0, 0))
            if apart:
                os.dup2(os.open(apart, os.O_WRONLY | os.O_CREAT | os.O_TRUNC), 2)
            os.chdir(folder)
            command = [sys.executable, "-m", "intents.cli", *map(str, args)]
            os.execve(sys.executable, command, CLEAN | {"TERM": "xterm-256color"} | (env or {}))
        finally:
            os._exit(99)
    seen = b""
    while True:
        if not select.select([fd], [], [], max(0, start + PATIENCE - time.monotonic()))[0]:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
            stop(f"intents {' '.join(map(str, args))} on a terminal does not end")
        try:
            more = os.read(fd, 65536)
        except OSError:
            more = b""
        if not more:
            break
        seen += more
        if after and after.encode() in seen:
            os.write(fd, CTRL_C)
            after = None
    ended = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
    os.close(fd)
    # The terminal makes a carriage return and a line feed of each line feed.
    return Drawn(ended, seen.decode(errors="replace").replace("\r\n", "\n"), time.monotonic() - start)


def without_escapes(text):
    return ESCAPE.sub("", text)


def cells(char):
    return 0 if unicodedata.combining(char) else 2 if unicodedata.east_asian_width(char) in "WF" else 1


# As much of a terminal as a command needs that prints lines and redraws a few of them. What it does not know is in unknown.
class Screen:
    def __init__(self, text, columns, height=50):
        self.columns, self.height = columns, height
        self.rows, self.x, self.y = [{}], 0, 0
        self.pen, self.cursor, self.wrap = {"fg": None, "bg": None, "style": frozenset()}, True, True
        self.colours, self.grounds, self.unknown, self.wrapped = set(), set(), set(), []
        self.frames, self.glyphs = [], []
        at = 0
        while at < len(text):
            if found := ESCAPE.match(text, at):
                self.escape(found)
                at = found.end()
                continue
            self.put(text[at])
            at += 1

    def put(self, char):
        if char == "\n":
            self.x = 0
            self.down()
        elif char == "\r":
            self.frame()
            self.x = 0
        elif char == "\b":
            self.x = max(0, self.x - 1)
        elif ord(char) < 32:
            self.unknown.add(repr(char))
        elif wide := cells(char):
            if self.x + wide > self.columns:
                if not self.wrap:
                    self.x = self.columns - wide
                else:
                    self.wrapped.append(self.line(self.y))
                    self.x = 0
                    self.down()
            self.rows[self.y][self.x] = (char, self.pen["fg"], self.pen["bg"])
            for more in range(1, wide):
                self.rows[self.y][self.x + more] = ("", self.pen["fg"], self.pen["bg"])
            self.x += wide
            if char in MARKS:
                self.glyphs.append((char, self.pen["fg"]))

    def down(self):
        self.y += 1
        while len(self.rows) <= self.y:
            self.rows.append({})

    # A picture is over when the tool goes back to draw over it.
    def frame(self):
        if self.rows[self.y] or len(self.rows) > 1:
            self.frames.append([dict(row) for row in self.rows[-self.height:]])

    def escape(self, found):
        numbers, what, other = found.groups()
        if what is None:
            # A title or a link draws nothing. Other short escapes are not expected here.
            if other:
                self.unknown.add(repr(found[0]))
            return
        n = int(numbers) if (numbers or "").isdigit() else 0
        top = max(0, len(self.rows) - self.height)
        if what == "m":
            self.colour(numbers)
        elif what == "K":
            keep = {0: lambda x: x < self.x, 1: lambda x: x > self.x, 2: lambda x: False}[n]
            self.rows[self.y] = {x: cell for x, cell in self.rows[self.y].items() if keep(x)}
        elif what == "J" and n == 0:
            self.rows[self.y] = {x: cell for x, cell in self.rows[self.y].items() if x < self.x}
            self.rows[self.y + 1:] = [{} for _ in self.rows[self.y + 1:]]
        elif what in "AF":
            self.frame()
            self.y = max(top, self.y - max(n, 1))
            self.x = 0 if what == "F" else self.x
        elif what in "BE":
            self.y = min(len(self.rows) - 1, self.y + max(n, 1))
            self.x = 0 if what == "E" else self.x
        elif what == "C":
            self.x = min(self.columns - 1, self.x + max(n, 1))
        elif what == "D":
            self.x = max(0, self.x - max(n, 1))
        elif what == "G":
            self.x = max(n, 1) - 1
        elif what in "hl" and numbers == "?25":
            self.cursor = what == "h"
        elif what in "hl" and numbers == "?7":
            self.wrap = what == "h"
        elif not (what in "hl" and numbers == "?2026"):
            self.unknown.add(repr(found[0]))

    def colour(self, numbers):
        codes = [int(n) if n else 0 for n in re.split("[;:]", numbers or "0")]
        while codes:
            code = codes.pop(0)
            if code == 0:
                self.pen = {"fg": None, "bg": None, "style": frozenset()}
            elif code in (38, 48) and codes[:1] == [2]:
                self.pen["fg" if code == 38 else "bg"] = found = tuple(codes[1:4])
                (self.colours if code == 38 else self.grounds).add(found)
                del codes[:4]
            elif code in (39, 49):
                self.pen["fg" if code == 39 else "bg"] = None
            elif 1 <= code <= 9:
                self.pen["style"] |= {code}
            elif 22 <= code <= 29:
                self.pen["style"] -= {1, 2} if code == 22 else {code - 20}
            else:
                # One of the terminal's own colours, whatever the owner's theme makes of it.
                self.colours.add(f"palette {code} {codes}")
                self.pen["fg"] = f"palette {code}"
                if code in (38, 48):
                    del codes[:2]

    def line(self, y):
        row = self.rows[y]
        return "".join(row[x][0] if x in row else " " for x in range(max(row, default=-1) + 1)).rstrip()

    def lines(self):
        found = [self.line(y) for y in range(len(self.rows))]
        while found and not found[-1]:
            found.pop()
        return found


# One project that has a bit of everything: each verdict, a mistake, texts longer than a narrow window, and a commit.
PAGE = f"""# Page

Some words before.

## Tabs and panes

{HEAD}| tabs-1 | Open a tab, in the folder you are in now, so that you do not have to go there again by hand. | `C-a c` | `d01`, `d02` |
| tabs-2 | Leave and come back with everything still running, so closing a window loses nothing at all. | `C-a d` | `d01` |
| tabs-3 | Close a pane. | `C-a x` | `d01`. Real: tried. |
| tabs-4 | Read the café list. | `ph ls`, or `ph ls --json` when an agent asks for it | `d02` |

## Notifications

{HEAD}| notifications-11 | Be told wherever you are when an agent waits for you. | automatic | `d02`, `d99` |
| notifications-12 | Nobody proves this one. | x | None. |
"""
FILES = {
    "intents.toml": TOML.replace('"true {name}"', '"sh {path}"'),
    "intents.md": PAGE,
    f"{TESTS}d01-asks-the-real-program.wf": "# ref: tmux\ntmuxcopy() { echo hello from d01 >&2; }\ntmuxcopy\n",
    f"{TESTS}d02-the-answer-is-our-own.wf": "# ref: own\necho hello from d02 >&2\nexit 3\n",
    f"{TESTS}d03-proves-nothing.wf": "# ref: recording gone.txt\n",
    "old.md": "# Old\n\n## A list\n\n| What | How | Proof |\n|---|---|---|\n| Read it. | x | None. |\n",
}


def small_project(name):
    folder = project(name, {})
    made = "".join(f"M 100644 inline {path}\ndata {len(text.encode())}\n{text}\n" for path, text in FILES.items())
    message = "The first one\n\nIntent: tabs-1, gone-1\n"
    # The date is fixed, so the commit has the same name each time.
    who = "committer C <c@example.org> 1760000000 +0000"
    run_git(folder, "init", "-b", "main")
    run_git(folder, "fast-import", "--quiet", stdin=f"commit refs/heads/main\n{who}\ndata {len(message)}\n{message}{made}")
    run_git(folder, "reset", "--hard", "main")
    return folder


# Every command once, as a day goes by. call(folder, args) gives exit, stdout and stderr. Only the clock differs from run to run.
STORY = [
    [], ["check"], ["list"], ["tests"], ["tests", "--unbacked"], ["commits", "HEAD"], ["finding", "close the pane"],
    ["finding", "nobody knows"], ["looked", "tabs-1", "tabs-3"], "somebody edits a text", ["list", "--changed"], ["prove", "--all"],
    ["add", "--section", "Notifications", "--what", "Read a | b.", "--how", "x"], ["print"], ["print", "--plain"], ["list", "gone-1"],
    "another page", ["load", "old.md"],
]


def tell(folder, call, *more):
    said = []
    for args in STORY:
        if args == "somebody edits a text":
            write(folder, {"intents.md": PAGE.replace("Close a pane.", "Close a pane or a tab.")})
        elif args == "another page":
            write(folder, {"intents.toml": FILES["intents.toml"].replace("intents.md", "new.md")})
        else:
            code, out, err = call(folder, *args, *more)
            said.append({"args": args, "exit": code, "stdout": no_clock(out), "stderr": err})
    return said


def no_clock(text):
    text = re.sub(r"\b\d+\.\d+ s\b", "N s", re.sub(r'("seconds": )[\d.e-]+', r"\1N", text))
    return re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(Z|\+00:00)?", "TIME", text)

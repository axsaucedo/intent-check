# ref: recording tests/real/look/phactory.rs
# ADR-003: the colours and marks. phactory's own source, frozen, says what they are. ADR-003 is held against it, and so is what each
# command really draws on a terminal.
import re

from helpers import ROOT, finish, same
from terminal import STORY, Screen, on_terminal, small_project, tell, without_escapes

source = (ROOT / "tests/real/look/phactory.rs").read_text()
adr = next((ROOT / ".github/adrs/001-intent-log/adrs").glob("ADR-003*")).read_text()


def triple(text):
    return tuple(int(n) for n in re.search(r"\((\d+), (\d+), (\d+)\)", text).groups())


constant = {name: triple(value) for name, value in re.findall(r"const (\w+): [^=]+= (\(\d+, \d+, \d+\));", source)}
state = {name: constant.get(value) or triple(value) for name, value in re.findall(r'"(\w+)" => (K_\w+|\(\d+, \d+, \d+\)),', source)}
mark = dict(re.findall(r'\("(\w+)", false\) => "(.)"', source))
turning = re.findall(r'"(.)"', re.search(r'"working", false\) => \[(.*?)\]', source)[1])
_, blue, pink = [triple(t) for t in re.findall(r"\(\d+, \d+, \d+\)", source.split("const THEMES")[1])[:3]]
NEON, DEEP, GREY = constant["NEON"], constant["NEON_DEEP"], constant["GREY"]
assert (NEON, DEEP) == ((184, 44, 255), (55, 13, 77)) and len(turning) == 4, "the recording is not read right"

# What ADR-003 says next to each number.
wanted = {
    "`{}` for what glows": NEON, "`{}` for a ground": DEEP, "blue `{}`": blue, "hot pink `{}`": pink, "text `{}`": constant["BRIGHT"],
    "dim `{}`": constant["DIM"], "lines `{}`": GREY, "green `{}`": state["done"], "red `{}`": state["error"],
    "running is `{}`": state["working"], "amber `{}`": state["blocked"],
}
for words, colour in wanted.items():
    same(f"ADR-003 has phactory's number for {words.format('...')}", words.format(colour) in adr, True)
named = {triple(t) for t in re.findall(r"\(\d+, \d+, \d+\)", adr)}
same("ADR-003 names no other colour", named, set(wanted.values()))
for name, words in {"done": "passed", "error": "failed", "working": "running", "idle": "never", "blocked": "changed"}.items():
    same(f"ADR-003 has phactory's mark for {name}", f"`{mark[name]}` {words}" in adr, True)

folder = small_project("look-colours")
seen = {}


def draw(folder, *args):
    drawn = on_terminal(folder, *args)
    seen[" ".join(args)] = Screen(drawn.text, 100)
    return drawn.exit, without_escapes(drawn.text), ""


tell(folder, draw)
assert len(seen) == sum(isinstance(args, list) for args in STORY), "two commands have one name"
for name, screen in seen.items():
    if name == "list gone-1":
        # A refusal is one line on stderr. ADR-003 speaks of standard output.
        continue
    same(f"intents {name}: colours that ADR-003 does not name", (screen.colours | screen.grounds) - named, set())
    same(f"intents {name}: has neon", NEON in screen.colours | screen.grounds, True)
    same(f"intents {name}: the deep purple is a ground and never a letter", DEEP in screen.colours, False)

# A mark has the colour of its state, and none of those four is on the screen without its mark.
colour_of = {mark["done"]: "done", mark["error"]: "error", mark["blocked"]: "blocked"} | dict.fromkeys(turning, "working")
four = {state[name] for name in ("done", "error", "blocked", "working")}
for name, screen in seen.items():
    drawn = {(char, front) for char, front in screen.glyphs if char in colour_of}
    same(f"intents {name}: marks in another colour than phactory's", {(c, f) for c, f in drawn if f != state[colour_of[c]]}, set())
    used = (screen.colours | screen.grounds) & four
    same(f"intents {name}: a colour of a state without its mark", used - {state[colour_of[c]] for c, _ in drawn}, set())
places = [("check", "error"), ("list --changed", "blocked"), ("list", "idle"), *(("prove --all", s) for s in ("error", "done", "working"))]
for name, what in places:
    same(f"intents {name}: has the mark {mark[what]}", mark[what] in {c for c, _ in seen[name].glyphs}, True)


# The colour of the letters of one word, where it stands first.
def colour_of_word(screen, word):
    for y, row in enumerate(screen.rows):
        if (x := screen.line(y).find(word)) >= 0:
            return {row[x + n][1] for n in range(len(word))}
    return "not there"


for name, word in (("list", "tabs-1"), ("list", "notifications-12"), ("print", "tabs-1"), ("print", "Notifications"), ("", "3")):
    same(f"intents {name}: {word} glows", colour_of_word(seen[name], word), {NEON})

# The bar: three verdicts in three colours, and the longer one has more cells. The project has 3, 2 and 1 of them.
shapes = [[cell[1:] for cell in row.values() if not cell[0].isalnum()] for row in seen[""].rows]
bars = [[sum(colour in cell for cell in row) for colour in (NEON, pink, GREY)] for row in shapes]
bar = next((b for b in bars if all(b)), [0, 0, 0])
same(f"the bar shows 3 outside, 2 own and 1 nothing, with {bar} cells", bar[0] > bar[1] > bar[2] > 0, True)
finish()

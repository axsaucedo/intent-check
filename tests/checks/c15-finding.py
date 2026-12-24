# ref: own
# Feature 8 and README, "Findings": the exact words, scores and order, no answer as an answer, and an example on the real page.
import re
import shutil

from helpers import HEAD, ROOT, ask, counts_first, finish, project, run, same

PAGE = f"""## Things

{HEAD}| t-1 | Copy text with the mouse. | drag | None. |
| t-2 | Scroll the text with a wheel. | mouse wheel | None. |
| t-3 | Paste text. | middle button | `mouse` wheel |
| t-4 | Close the window. | button | None. |
| t-5 | Close the window and keep everything. | `Close` | None. |
| t-6 | Open windows from this list. | menu | None. |
| t-7 | Open windows from that list. | menu | None. |
| t-8 | Open windows without a list. | menu | None. |
| t-9 | Open windows by name, from a list. | menu | None. |
| t-10 | Open windows by a list. | menu | None. |
| t-11 | Open windows and a list. | menu | None. |
"""
folder = project("finding", {"intents.md": PAGE})


def finding(text, at=folder):
    return [(c["id"], round(c["score"], 6), sorted(c["words"])) for c in ask(at, "finding", text)["candidates"]]


# mouse is in 2 intents, text in 3, wheel in 1, close and window in 2, button in 2. Written out by hand.
text, mouse, wheel, half = 1 / 3, 1 / 2, 1, 1 / 2
wanted = [("t-2", round(text + mouse + wheel, 6), ["mouse", "text", "wheel"]), ("t-1", round(text + mouse, 6), ["mouse", "text"])]
same("best first, and words in How count but not those in the proof", finding("The mouse wheel eats my text"), wanted)
same("case, marks and a word said twice change nothing", finding("TEXT, text: (mouse)-Wheel! Mouse."), wanted)
tie = [("t-4", 2 * half, ["close", "window"]), ("t-5", 2 * half, ["close", "window"])]
same("a tie goes in page order", finding("the window did not close"), tie)
same("each shared word adds its part", finding("close the window with a button")[0], ("t-4", 3 * half, ["button", "close", "window"]))
same("no more than five, the first of the page", [c[0] for c in finding("open windows list")], ["t-6", "t-7", "t-8", "t-9", "t-10"])

none = {
    "words nobody has": "Printing smells of toast",
    "one word shared, twice": "wheel and wheel",
    "short words and those that say nothing": "this and that, from the, with a, without by",
    "another form of a word is another word": "closed the windowed mice",
    "a word only in the proof, and one in the text": "paste with the wheel",
}
for what, words in none.items():
    same(what, finding(words), [])
said = run(folder, "finding", none["words nobody has"])
counts_first("finding", said, 0, 0, 11)
honest = re.search(r"\bnone\b", said.stdout.split("\n", 1)[-1], re.I)
same("none is an answer and not a failure", (said.returncode, bool(honest)), (0, True))
said = run(folder, "finding", "The mouse wheel eats my text").stdout
same("a person sees the best first", 0 < said.find("t-2") < said.find("t-1"), True)

# The real page. The ids are looked up by the text, and the scores are counted again here, by the rule in the README.
folder = project("finding-real", {})
shutil.copytree(ROOT / "tests/real/tests", folder / "tests")
shutil.copytree(ROOT / "tests/real/adrs", folder / "adrs")
ask(folder, "load", "adrs/features.md")
intents = ask(folder, "list")["intents"]
SILENT = set("that this with from your have what when which where then them they into once after before without nothing".split())
FINDINGS = {
    "The history search in copy mode finds nothing with vi keys": "Search the history.",
    "Splits lose their focus after a crash or a reboot": "Get your tabs, splits, zoom and focus back",
    "The daemon keeps growing with a long history": "Keep a long history per pane",
}


def by_the_rule(text, word):
    def words(s):
        return {w for w in re.findall(word, s.lower()) if len(w) >= 4} - SILENT

    has = [words(i["what"] + " " + i["how"]) for i in intents]
    shared = [(i, words(text) & h) for i, h in zip(intents, has, strict=True)]
    scored = [(i["id"], sum(1 / sum(w in h for h in has) for w in both), sorted(both)) for i, both in shared if len(both) > 1]
    return [(i, round(s, 6), w) for i, s, w in sorted(scored, key=lambda c: -round(c[1], 9))[:5]]


for words, best in FINDINGS.items():
    rule = by_the_rule(words, r"[a-z]+")
    # The README does not say what an underscore or an apostrophe does, so a finding where it matters is no use here.
    assert rule and rule == by_the_rule(words, r"[\w'-]+"), f"the check itself is wrong: {words!r} depends on what a word is"
    found = finding(words, folder)
    same(f"the real page, {words!r}", found, rule)
    if found:
        same(f"the best for {words!r}", next(i["what"] for i in intents if i["id"] == found[0][0]).startswith(best), True)
finish()

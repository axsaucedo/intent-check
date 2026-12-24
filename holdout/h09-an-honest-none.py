# ref: own
# Findings asked on the real page. No program suggests in this way, so the answers are worked out again here from the README.
import re
import shutil
from collections import Counter

from common import HEAD, ROOT, Project, counts, done, expect, numbers

# README: "A word has four or more letters, in lower case, and is not one of:"
SKIP = set("that this with from your have what when which where then them they into once after before without nothing".split())


def words(text):
    return {w for w in re.findall(r"[^\W\d_]+", text.lower()) if len(w) >= 4 and w not in SKIP}


p = Project(tests="tests/workflows/*.wf", programs='tmux = "tmuxcopy"')
shutil.copytree(ROOT / "tests/real/tests/workflows", p.dir / "tests/workflows")
p.run("load", str(ROOT / "tests/real/adrs/features.md"))
listed = list(p.intents().values())
have = {i["id"]: words(i["what"] + " " + i["how"]) for i in listed}
often = Counter(w for found in have.values() for w in found)


def ask(text):
    found, plain = p.json("finding", text), p.run("finding", text)
    expect(f"{text!r}: the first line counts as JSON does", counts(plain.out), numbers(found["summary"]))
    got = found["candidates"]
    # README: "Its score is the sum of 1/n over those words". "A candidate shares at least two different words".
    want = [(sum(1 / often[w] for w in words(text) & have[i["id"]]), i["id"]) for i in listed if len(words(text) & have[i["id"]]) >= 2]
    # README: "up to five", "best first", "Ties go in page order."
    want = sorted(want, key=lambda pair: -round(pair[0], 9))[:5]
    expect(f"{text!r}: the candidates", [c["id"] for c in got], [i for _, i in want])
    for c, (score, i) in zip(got, want, strict=False):
        expect(f"{text!r}: the words of {c['id']}", sorted(c["words"]), sorted(words(text) & have.get(c["id"], set())))
        # The digits after the point are not promised.
        expect(f"{text!r}: the score of {i}", abs(c["score"] - score) < 0.01, True)
        expect(f"{text!r}: the text names {c['id']}", c["id"] in plain.out, True)
    return [c["id"] for c in got]


# A finding in the words of an intent finds this intent. The row is taken from the frozen page and not from the tool.
expect("the words of an intent lead to it", ask("Closing a window loses everything that was still running")[:1],
       [i["id"] for i in listed if "so closing a window loses nothing" in i["what"]])
ask("The scrollback jumps when I select text and copy it with the mouse")
ask("NOTIFICATIONS, notifications: a click on the banner opens the wrong pane!")
# intents.md, links-6: "get candidates, or an honest none."
for text in ("The espresso machine leaks", "That is what they have, and then nothing", "window", "window window WINDOW window."):
    expect(f"{text!r} belongs to nothing", ask(text), [])

# Two rows with the same words are a tie. A word in the proof or in the heading is no word of the intent.
p = Project()
p.write("intents.md", "## Garden machinery\n\n" + HEAD + "| garden-2 | Water the roses, slowly. | `hose` | None. |\n"
        "| garden-1 | Water the roses, slowly. | `hose` | Tried with purple tulips. |\n"
        "| garden-3 | Полить красные розы. | `hose` | None. |\n")
listed = list(p.intents().values())
have = {i["id"]: words(i["what"] + " " + i["how"]) for i in listed}
often = Counter(w for found in have.values() for w in found)
expect("a tie goes in page order", ask("the roses get no water"), ["garden-2", "garden-1"])
expect("proof and heading are not searched", ask("purple tulips in the garden machinery"), [])
expect("other alphabets have words too", ask("Кто полить забыл? Красные цветы"), ["garden-3"])
done()

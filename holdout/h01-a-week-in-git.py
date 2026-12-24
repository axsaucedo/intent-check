# ref: program git
# A person and an agent keep one page in a git repository for a week. Git says what changed and which ids there ever were.
import re

from common import HEAD, Project, done, expect

p = Project()
p.write("intents.md", "# Shop\n\nWhat the shop does.\n\n## The basket\n\n" + HEAD + "\n## Pay\n\n" + HEAD + "\nThe end.\n")
p.write("tests/t01-put.sh", "# ref: own\ntrue\n")
p.commit("chore: an empty page")


def add(section, what, *more):
    answer = p.json("add", "--section", section, "--what", what, "--how", "`shop`", *more)
    return answer["intent"]["id"]


def highest(word):
    log = p.git("log", "-p", "--full-history", "-m", "--", p.page) + p.read()
    return max([int(n) for n in re.findall(rf"\| {word}-(\d+) \|", log)] or [0])


# README: "A new id takes ... the first word of the nearest heading above, in lower case, skipping a, an and the."
expect("the first id of a table comes from its heading", add("The basket", "Put a thing in, to buy it later."), "basket-1")
# README: "Add an intent at the end of the section's table". ADR-001: "All other text and all other tables are kept as they are."
expect("add changes the page by one line and no other file", p.git("diff", "--numstat").split(), ["1", "0", "intents.md"])
expect("add leaves nothing else behind", p.git("status", "--porcelain").split(), ["M", "intents.md"])
second = add("The basket", "Take a thing out, to change your mind.", "--proof", "`t01`")
expect("a second intent goes on in the same table", second, "basket-2")
expect("the second intent is below the first", p.line("| basket-2 |"), p.line("| basket-1 |") + 1)
# README: "The proof is None. if you give none."
expect("no proof is written as None.", p.intents()["basket-1"]["proof"], "None.")
expect("a clean page has no mistake", p.mistakes(), [])
p.commit("docs: two intents")

# README: "unknown-test (a proof that names a test that does not exist)". A renamed test breaks the link, and the line is the row's.
p.git("mv", "tests/t01-put.sh", "tests/t02-put.sh")
expect("a renamed test breaks its link", p.mistakes(), [("intents.md", p.line("| basket-2 |"), "unknown-test")])
expect("a broken link proves nothing", p.intents()["basket-2"]["proved_by"], "nothing")
p.change("`t01`", "`t02`")
expect("the repaired link is whole", p.mistakes(), [])
expect("the repaired link proves again", p.intents()["basket-2"]["tests"], ["t02"])
p.commit("test: rename the test and its link")

# README: "Its number is one above the highest that word ever had, in the page and in its git history."
row = next(r for r in p.read().split("\n") if r.startswith("| basket-2 |"))
p.change(row + "\n", "")
p.commit("docs: drop an intent")
high = highest("basket")
expect("an id that is gone is not given again", add("The basket", "See the sum, to know what it costs."), f"basket-{high + 1}")
p.commit("docs: one more")

# Two branches each add an intent to one table. Git cannot see that they took the same id. The check must.
p.git("switch", "-q", "-c", "left")
expect("the left branch takes pay-1", add("Pay", "Pay by card, to be done at once."), "pay-1")
p.commit("docs: pay by card")
p.git("switch", "-q", "main")
expect("the right branch takes pay-1 too", add("Pay", "Pay by bill, to pay later."), "pay-1")
p.commit("docs: pay by bill")
p.git("-c", "merge.default=union", "merge", "-q", "--no-ff", "-m", "merge left", "left")
rows = [n for n, text in enumerate(p.read().split("\n"), 1) if text.startswith("| pay-1 |")]
expect("git keeps both rows", len(rows), 2)
# README: "A double is reported at each row or file after the first."
expect("the double id is found at the later row", p.mistakes(), [("intents.md", rows[-1], "double-id")])
# README: "Every row with four cells is an intent, also with a double or bad id."
expect("both rows are listed", [i["id"] for i in p.json("list", "pay-1")["intents"]], ["pay-1", "pay-1"])
lines = p.read().split("\n")
lines[rows[-1] - 1] = lines[rows[-1] - 1].replace("pay-1", "pay-2")
p.write("intents.md", "\n".join(lines))
expect("a new number repairs it", p.mistakes(), [])
p.commit("fix: give one of the two a new id")

# An intent that lived and died on a side branch is in the history of the page as well, though a plain git log of the file hides it.
p.git("switch", "-q", "-c", "idea")
idea = add("Pay", "Pay with a song.")
p.commit("docs: an idea")
p.change(next(r for r in p.read().split("\n") if "with a song" in r) + "\n", "")
p.commit("docs: no, not that")
p.git("switch", "-q", "main")
p.write("notes.txt", "x\n")
p.commit("docs: notes")
p.git("merge", "-q", "--no-ff", "-m", "merge idea", "idea")
high = highest("pay")
expect("the check sees the dead id in git", idea, f"pay-{high}")
expect("an id that died on a merged branch is not given again", add("Pay", "Pay in parts, to buy more."), f"pay-{high + 1}")
p.commit("docs: pay in parts")

# The page moves to a folder. An id that was dropped before the move was still an id of this page.
last = add("Pay", "Pay with a shell.")
p.commit("docs: shells")
p.change(next(r for r in p.read().split("\n") if "with a shell" in r) + "\n", "")
p.commit("docs: no shells")
(p.dir / "docs").mkdir()
p.git("mv", "intents.md", "docs/intents.md")
p.change('"intents.md"', '"docs/intents.md"', "intents.toml")
p.page = "docs/intents.md"
p.commit("docs: move the page")
followed = p.git("log", "--follow", "-p", "--format=", "--", p.page)
expect("the check sees the old id through the move", f"| {last} |" in followed, True)
expect("an id from before the page moved is not given again", add("Pay", "Pay in cash, to need no bank."), f"pay-{int(last[4:]) + 1}")
done()

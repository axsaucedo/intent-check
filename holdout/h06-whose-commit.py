# ref: program git
# After a week somebody asks whose commit it was. Git gives the shas, the order, the subjects and the files that changed.
from common import HEAD, Project, counts, done, expect, numbers

p = Project()
ROW = "| shop-{} | {} | `shop` | {} |\n"
p.write("intents.md", "## Shop\n\n" + HEAD + ROW.format(1, "Open the door.", "`t01`") + ROW.format(2, "Sell bread.", "`t02`")
        + ROW.format(3, "Sell cake.", "`t02`, `t03`"))
for n in (1, 2, 3, 4):
    p.write(f"tests/t0{n}-x.sh", "# ref: own\ntrue\n")
expected = {}


def commit(message, named=(), unknown=(), linked=(), added=()):
    sha = p.commit(message)
    expected[sha] = {"subject": message.split("\n")[0], "named": list(named), "unknown": list(unknown), "linked": sorted(linked),
                     "added_with_code": list(added)}
    return sha


# README: "Adding, deleting or renaming a test is a change to it." The page "as it is now" gives t04 to shop-4.
# "intents.toml does not count as code."
base = commit("chore: page, tests and settings", linked=["shop-1", "shop-2", "shop-3", "shop-4"])
p.write("shop.py", "door = 1\n")
# README: "A commit belongs to the intents it names in its message, in a line Intent: tabs-1, tabs-4".
commit("feat: a door that opens\n\nPeople could not get in.\n\nIntent: shop-1, shop-2\nReviewed-by: Bo <bo@example.org>",
       named=["shop-1", "shop-2"])
p.write("tests/t02-x.sh", "# ref: own\ntrue && true\n")
# README: "and to the ones whose tests it changes ... since one test can prove many intents".
commit("test: look at the bread twice", linked=["shop-2", "shop-3"])
p.write("shop.py", "door = 2\n")
# A row that is only edited beside code is not an added one.
p.change("Sell cake.", "Sell cakes.")
# README: "A named id that is not in the page is shown as unknown."
commit("fix: a wrong name\n\nIntent: shop-99", unknown=["shop-99"])
# README: "The line must begin with Intent:".
p.write("shop.py", "door = 3\n")
commit("fix: talk about shop-1\n\nThis is for shop-1, so Intent: shop-1 would be right.")
# README: "An intent whose row is added by a commit that also changes a file other than the page, the state and the tests".
p.change("`t03` |\n", "`t03` |\n" + ROW.format(4, "Sell tea.", "`t04`"))
p.write("shop.py", "tea = 1\n")
commit("feat: tea, with the wish for it", added=["shop-4"])
p.change("`t04` |\n", "`t04` |\n" + ROW.format(5, "Sell milk.", "None."))
commit("docs: wish for milk before it is there")
# README: "the ids are separated by commas or spaces, and there may be several such lines."
p.write("shop.py", "milk = 1\n")
commit("feat: milk, наконец\n\nIntent: shop-5 shop-1\nIntent: shop-3, shop-98", named=["shop-5", "shop-1", "shop-3"], unknown=["shop-98"])
# The page goes along with the rename, so the link is whole again in the page "as it is now".
p.git("mv", "tests/t03-x.sh", "tests/t05-x.sh")
p.change("`t03`", "`t05`")
commit("test: give a test a better name", linked=["shop-3"])
p.git("switch", "-q", "-c", "topic")
p.write("tests/t01-x.sh", "# ref: own\ntrue || true\n")
topic = commit("test: try the door on a branch", linked=["shop-1"])
p.git("switch", "-q", "main")
p.write("notes.txt", "x\n")
main = commit("docs: notes nobody asked for")
p.git("merge", "-q", "--no-ff", "-m", "merge: the topic", "topic")
# README: "a merge with its first parent".
merge = p.git("rev-parse", "HEAD").strip()
expected[merge] = {"subject": "merge: the topic", "named": [], "unknown": [], "linked": ["shop-1"], "added_with_code": []}
expect("the page is sound", p.mistakes(), [])


def ask(*args):
    found = p.json("commits", *args)
    # README: "Every command but print begins with one line that counts the intents", and the same question has one answer.
    text = p.run("commits", *args).out
    expect(f"{args}: the first line counts as JSON does", counts(text), numbers(found["summary"]))
    for c in found["commits"]:
        expect(f"{args}: the text has the whole sha and the subject", c["sha"] in text and c["subject"] in text, True)
        want = expected[c["sha"]]
        # The order of ids is not promised, and an id is not said twice.
        expect(f"{want['subject']}: whose it is", {k: v if k == "subject" else sorted(v) for k, v in c.items() if k != "sha"},
               {k: v if k == "subject" else sorted(v) for k, v in want.items()})
    return [c["sha"] for c in found["commits"]]


for asked in (f"{base}..main", "topic..main", f"{main}..topic", "main..topic"):
    # README: "Commits come in the order of git log, merges too, with the whole sha."
    expect(f"{asked} is what git log says", ask(asked), p.git("log", "--format=%H", asked).split())
# README: "a commit (HEAD) or a range (main..topic)". One commit is one answer, also for the first commit there is.
for one in ("HEAD", base, topic[:10], "topic"):
    expect(f"{one} is one commit", ask(one), p.git("rev-parse", one).split())
# README: "--none keeps a commit that names no known id and changes no linked test."
none = [c for c in p.git("log", "--format=%H", f"{base}..main").split() if not expected[c]["named"] and not expected[c]["linked"]]
expect("the check has commits of both kinds", 2 < len(none) < len(expected), True)
expect("--none keeps the ones that belong to nothing", ask(f"{base}..main", "--none"), none)

# README: "Commits are compared with the page as it is now." A row that goes takes the answer with it, and an uncommitted page is now.
p.change(ROW.format(1, "Open the door.", "`t01`"), "")
expected[topic]["linked"] = []
expect("an intent that is gone owns no commit", ask(topic, "--none"), [topic])
done()

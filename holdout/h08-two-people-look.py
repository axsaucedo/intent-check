# ref: program git
# Two branches each look at an intent, and git merges the state file. Git says whether it merges, and the tool must read the result.
from common import HEAD, Project, done, expect

p = Project()
p.write("intents.md", "## Shop\n\n" + HEAD + "".join(f"| shop-{n} | Sell thing {n}. | `sell {n}` | `t01` |\n" for n in range(1, 10)))
p.write("tests/t01-x.sh", "# ref: own\ntrue\n")
ids = [f"shop-{n}" for n in range(1, 10)]


def states():
    return [p.intents()[i]["looked"] for i in ids]


expect("nobody looked yet", states(), ["never"] * 9)
expect("somebody looks at all", p.run("looked", *ids).returncode, 0)
# README: "intents-state.json lies beside intents.toml and belongs in git."
expect("the state is a file for git", "?? intents-state.json" in p.git("status", "--porcelain"), True)
for n in (1, 9):
    p.change(f"Sell thing {n}.", f"Sell good thing {n}.")
expect("two texts changed", states(), ["changed", *["current"] * 7, "changed"])
p.commit("docs: better words")

p.git("switch", "-q", "-c", "left")
p.run("looked", "shop-1")
# ADR-001: "one line for each intent, so that two branches seldom touch the same line".
expect("one look is one changed line", p.git("diff", "--numstat").split(), ["1", "1", "intents-state.json"])
p.commit("docs: look at the first")
p.git("switch", "-q", "main")
p.run("looked", "shop-9")
p.commit("docs: look at the last")
p.git("merge", "-q", "--no-ff", "-m", "merge left", "left", ok=False)
expect("git merges the two looks without a conflict", p.git("status", "--porcelain"), "")
expect("both looks count after the merge", states(), ["current"] * 9)

# The text changes on one branch while somebody looks at it on the other. The look was at the old text.
p.git("switch", "-q", "-c", "words")
p.change("Sell thing 5.", "Sell nothing 5.")
p.commit("docs: change the fifth")
p.git("switch", "-q", "main")
p.run("looked", "shop-5")
p.commit("docs: look at the fifth")
p.git("merge", "-q", "--no-ff", "-m", "merge words", "words")
expect("a look at the old text is not a look at the new one", p.intents("--changed").keys(), {"shop-5"})

# Both branches change and look at one intent. That is a conflict, and a half merged file must not be read as an answer or replaced.
for branch, word in (("one", "ones"), ("two", "twos")):
    p.git("switch", "-q", "-c", branch, "main")
    p.change("Sell nothing 5.", f"Sell {word} 5.")
    p.run("looked", "shop-5")
    p.commit(f"docs: {word}")
p.git("merge", "-q", "-m", "merge one", "one", ok=False)
expect("the check has a conflict", "<<<<<<<" in p.read("intents-state.json"), True)
p.git("checkout", "--ours", "intents.md")
torn = p.read("intents-state.json")
# README: "A state file that cannot be read is an error, and is never overwritten."
for ask in (("list",), ("looked", "shop-5"), ("prove", "shop-5")):
    ran = p.run(*ask)
    expect(f"{ask} with a torn state is refused in one line", (ran.returncode, len(ran.err.strip().split("\n"))), (2, 1))
    expect(f"{ask} leaves a torn state", p.read("intents-state.json") == torn, True)
p.git("checkout", "--ours", "intents-state.json")
expect("one side of the conflict is whole again", p.intents()["shop-5"]["looked"], "current")
done()

# ref: own
# Feature 4 on the real workflows. The three numbers are no recorded answer: an agent of this run read the steps by hand and
# wrote them down in research/spikes/refs.md, section "Joined with the page". So they are the agent's own, and the line above says it.
import shutil

from helpers import ROOT, ask, counts_first, finish, project, run, same

folder = project("real-answers", {})
shutil.copytree(ROOT / "tests/real/tests", folder / "tests")
shutil.copytree(ROOT / "tests/real/adrs", folder / "adrs")
ask(folder, "load", "adrs/features.md")

report = ask(folder)
same("intents by who proved them", report["summary"], {"intents": 161, "outside": 2, "own": 156, "nothing": 3})
counts_first("intents", run(folder), 2, 156, 3)
claims = {kind: (n["tests"], n["backed"]) for kind, n in report["claims"].items() if n["tests"]}
wanted = {"own": (194, 194), "program": (22, 1), "unclear": (3, 0), "owner": (1, 0)}
same("tests by claim, and those with something behind it", claims, wanted)

own = ask(folder, "list", "--own")["intents"]
same("list --own", (len(own), {i["proved_by"] for i in own}), (156, {"own"}))
outside = [i["what"] for i in ask(folder, "list")["intents"] if i["proved_by"] == "outside"]
same("the two that tmux itself proves", outside, ["Select and copy with your tmux vi keys.", "Search the history."])

# 22 say tmux and one asks it. The other 21, the owner's word and the three stories have nothing behind them.
unbacked = ask(folder, "tests", "--unbacked")["tests"]
same("tests --unbacked", (len(unbacked), "c02" in [t["name"] for t in unbacked]), (25, False))
wanted = {"c02": ("program", True, "outside"), "d02": ("program", False, "own")}
wanted |= {"a11": ("owner", False, "own"), "a08": ("unclear", False, "own")}
tests = ask(folder, "tests", *wanted)["tests"]
same("four tests by name", {t["name"]: (t["claims"], t["backed"], t["verdict"]) for t in tests}, wanted)
finish()

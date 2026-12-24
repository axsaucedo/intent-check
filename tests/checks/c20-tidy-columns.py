# ref: own
# ADR-003, "Space", on the real page: numbers of one, two and three digits stand below each other, and code marks that touch other
# text stay in pairs. Both were seen wrong in a picture of the first look, while every other check passed.
import shutil

from helpers import ROOT, ask, finish, project, same
from terminal import Screen, on_terminal

folder = project("tidy", {})
shutil.copytree(ROOT / "tests/real/tests", folder / "tests")
shutil.copytree(ROOT / "tests/real/adrs", folder / "adrs")
ask(folder, "load", "adrs/features.md")

lines = [line for line in Screen(on_terminal(folder, columns=120).text, 120).lines() if "with something behind it" in line]
same("the claims table has a line for each kind", len(lines), 4)
same("its words start in one column", len({line.index("with") for line in lines}), 1)
same("its numbers end in one column", len({len(line.rstrip()) for line in lines}), 1)

page = ask(folder, "list")["intents"]
glued = next(i for i in page if "`M-1`..`M-9`" in i["how"])
drawn = "\n".join(Screen(on_terminal(folder, "list", glued["id"], columns=120).text, 120).lines())
same("code that touches other text keeps both its marks", "`M-1`..`M-9`" in drawn, True)
same("code that stands alone has none", "C-a n/p" in drawn and "`C-a n/p`" not in drawn, True)
finish()

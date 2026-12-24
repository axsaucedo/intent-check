# ref: program git
# Pages as they come from other people and other systems. Git counts the lines an add changes, the file is the truth for the rest.
from common import HEAD, Project, done, expect

ROWS = "| tab-1 | Open a tab, in the folder you are in now. | `C-a c` | `t01` |\n| tab-2 | Close it. | `C-a \\| x` | None. |\n"
PAGE = "# Tool\n\nText with  two spaces and a tab\there.   \n\n## Tabs\n\n" + HEAD + ROWS


def project(page, **more):
    p = Project(**more)
    p.write(p.page, page)
    p.write("tests/t01-tab.sh", "# ref: own\ntrue\n")
    p.commit("chore: start")
    return p


def add(p, what, how="`x`", section="Tabs", **more):
    # Either the command is refused and the page is as before, or the intent is there as given and the page is sound.
    old, known = p.read(), len(p.json("list")["intents"])
    ran = p.run("add", "--section", section, "--what", what, "--how", how, **more)
    name = f"{section}: {what[:40]!r}, {how[:40]!r}"
    if ran.returncode:
        expect(f"{name}: a refused add leaves the page", p.read() == old, True)
        expect(f"{name}: a refused add says why in one line", len(ran.err.strip().split("\n")), 1)
        return False
    listed = p.json("list")["intents"]
    expect(f"{name}: there is one more intent", len(listed), known + 1)
    # README: "JSON gives a cell with \\| as |, and add takes it that way too."
    expect(f"{name}: it is read back as given", (what, how) in [(i["what"], i["how"]) for i in listed], True)
    expect(f"{name}: it makes no mistake", p.mistakes(), [])
    # ADR-001: "All other text and all other tables are kept as they are."
    now = p.read().split("\n")
    expect(f"{name}: every other line is kept", [r for r in old.split("\n") if r not in now], [])
    return True


# Windows line ends. ADR-001 keeps all other text as it is, so git must see one new line and none removed.
p = project(PAGE.replace("\n", "\r\n") + "\r\nThe end.\r\n")
expect("print keeps Windows line ends", p.run("print").out == p.read(), True)
expect("Windows line ends are no mistake", p.mistakes(), [])
expect("a cell has no line end in it", [i["proof"] for i in p.json("list")["intents"]], ["`t01`", "None."])
expect("an add to a Windows page works", add(p, "Rename a tab, to find it."), True)
expect("git sees one new line in a Windows page", p.git("diff", "--numstat").split(), ["1", "0", "intents.md"])

# No newline at the end, and the table is the last thing. The new row must not end up behind the old one on its line.
p = project(PAGE.rstrip("\n"))
expect("print adds no last newline", p.run("print").out == p.read(), True)
expect("a page without a last newline takes an add", add(p, "Rename a tab, to find it."), True)
expect("what was there is still the beginning", p.read().startswith(PAGE.rstrip("\n")), True)

# A page that begins with a byte order mark, as some editors write it.
p = project(chr(0xFEFF) + PAGE)
expect("print keeps the byte order mark", p.run("print").out == p.read(), True)
expect("a byte order mark is no mistake", p.mistakes(), [])

# Other alphabets, and an agent's shell that has no language set.
p = project(PAGE)
expect("other alphabets are added", add(p, "Открыть вкладку, 新しい窓, مرحبا, naïve 🙂.", "`ф`", LC_ALL="C"), True)
expect("print in a plain shell is the page", p.run("print", LC_ALL="C").out == p.read(), True)

# ADR-001: an id is "[a-z]+-[1-9][0-9]*", which these headings cannot give. add() holds for both outcomes: refused, or sound.
for heading in ("Вкладки", "Öffnen und schließen", "3 ways out", "The"):
    p = project(f"# Tool\n\n## {heading}\n\n{HEAD}")
    add(p, "Do a thing, for a reason.", section=heading)

# Text that could break a row or another line.
p = project(PAGE)
expect("a pipe is taken as it is", add(p, "Send a | b, to join two programs.", "`a | b`"), True)
expect("a very long text is taken", add(p, "word " * 20000 + "end."), True)
for text in ("Two\nlines.", "A Windows\r\nline.", "A stray\rreturn.", "Ends in a backslash \\", f"A {chr(0x2028)} separator.",
             "A form\x0cfeed."):
    add(p, text)
    add(p, "Fine.", text)
expect("the page is sound after all of that", p.mistakes(), [])

# No page: every question is refused in one line, not answered with nothing.
p = project(PAGE)
(p.dir / "intents.md").unlink()
for ask in ((), ("check",), ("list",), ("tests",), ("print",)):
    ran = p.run(*ask)
    # README: "2 when the command cannot be carried out, with one line on stderr that says why".
    expect(f"{ask} without a page", (ran.returncode, len(ran.err.strip().split("\n")), "intents.md" in ran.err), (2, 1, True))

# No tests yet: the first day of a project. README: "An intent that nothing proves is not a mistake."
p = Project()
p.write("intents.md", "## Tabs\n\n" + HEAD + "| tab-1 | Open a tab. | `t` | None. |\n")
expect("a project without tests has no mistake", p.mistakes(), [])
expect("and no test", p.json("tests")["tests"], [])
expect("and says so", p.json()["summary"], {"intents": 1, "outside": 0, "own": 0, "nothing": 1})

# A test file that is not text must not stop the answer about the others.
p = project(PAGE)
p.write("tests/t02-odd.sh", b"# ref: own\n\xff\xfe\x00 caf\xe9\n")
expect("a test with odd bytes is listed", [t["name"] for t in p.json("tests")["tests"]], ["t01", "t02"])

# Page and tests below the root, asked from a deep folder. README: "The tool looks for it in the current folder and then
# upwards", "Paths are seen from the folder of intents.toml."
p = Project(page="docs/plan/intents.md", tests="checks/*/*.sh")
p.write(p.page, "## Tabs\n\n" + HEAD + "| tab-1 | Open a tab. | `t` | `t01`, `checks/b/t02-y.sh` |\n"
        "| tab-2 | Close. | `t` | `t07`, `checks/b/t08-z.sh` |\n")
p.write("checks/a/t01-x.sh", "# ref: recording data/r.txt\ncat data/r.txt\n")
p.write("checks/b/t02-y.sh", "true\n")
p.write("checks/b/t01-again.sh", "true\n")
p.write("data/r.txt", "x\n")
p.write("src/very/deep/file.txt", "x\n")
for folder in (".", "src/very/deep", "docs/plan"):
    ran = p.run("check", cwd=folder)
    # README: "A double-test is at line 1 of the later path, and the first path is used."
    want = ["checks/b/t01-again.sh:1: double-test", f"{p.page}:6: unknown-test", f"{p.page}:6: unknown-test"]
    expect(f"check from {folder}", [": ".join(r.split(": ")[:2]) for r in ran.out.strip().split("\n")[1:]], want)
    first = p.json("tests", "t01", cwd=folder)["tests"]
    expect(f"tests from {folder}", [(t["path"], t["verdict"]) for t in first], [("checks/a/t01-x.sh", "outside")])
ran = p.run("add", "--section", "Tabs", "--what", "Move it.", "--how", "`m`", cwd="src/very/deep")
expect("add from a deep folder writes the page", (ran.returncode, "| tab-3 | Move it. |" in p.read()), (0, True))
expect("and makes no second page", (p.dir / "src/very/deep/docs").exists(), False)
done()

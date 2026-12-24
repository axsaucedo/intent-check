# ref: program git
# Git and the bytes on disk say whether a question, or a command that fails, changed a file.
from common import HEAD, Project, done, expect

p = Project()
p.write("intents.md", "# Shop\n\n## Shop\n\n" + HEAD + "| shop-1 | Open the door, to let people in. | `open` | `t01` |\n"
        "| shop-2 | Close the door, to go home. | `close` | None. |\n")
p.write("plain.md", "## Yard\n\n| What | How | Proof |\n|---|---|---|\n| Rake the leaves. | `rake` | None. |\n")
p.write("tests/t01-open.sh", "# ref: own\ntrue\n")
p.commit("chore: start")
before = p.files()


def same(what):
    now = p.files()
    expect(f"{what} changes no file", [k for k in before.keys() | now.keys() if before.get(k) != now.get(k)], [])


# README: only add, load, looked and prove are said to write, note or keep something. All others print, list, say or suggest.
asks = [(), ("check",), ("list",), ("list", "--unproved", "--own"), ("list", "shop-1"), ("tests",), ("tests", "t01"),
        ("tests", "--unlinked"), ("print",), ("print", "--plain"), ("--json",), ("list", "--changed"), ("commits", "HEAD"),
        ("commits", "HEAD", "--none"), ("finding", "the door does not open for people")]
for ask in asks:
    ran = p.run(*ask)
    # README: "Listing something is not a failure."
    expect(f"{ask} is carried out: {ran.err.strip()}", ran.returncode, 0)
    same(ask)
expect("git sees nothing new, not even an ignored file", p.git("status", "--porcelain", "--ignored", "-uall"), "")


def fails(*args, says=""):
    # README: "2 when the command cannot be carried out, with one line on stderr that says why".
    ran = p.run(*args)
    expect(f"{args} exits with 2", ran.returncode, 2)
    expect(f"{args} gives one line on stderr", (len(ran.err.strip().split("\n")), bool(ran.err.strip())), (1, True))
    # An unbuilt command fails too, but not for the reason asked for here.
    expect(f"{args} says why, with {says!r} in it: {ran.err.strip()}", says in ran.err and "not built" not in ran.err, True)
    same(args)


fails("add", "--section", "Garage", "--what", "Park.", "--how", "`park`", says="Garage")
fails("add", "--section", "Shop", "--what", "Park.", says="how")
fails("sweep", says="sweep")
# README: "An id or a test name that does not exist is an error (exit 2)." One good id beside it must not be half done.
fails("list", "shop-1", "shop-9", says="shop-9")
fails("tests", "t01", "t09", says="t09")
fails("looked", "shop-1", "shop-9", says="shop-9")
fails("prove", "shop-1", "shop-9", says="shop-9")
# README: "looked and prove with no id are errors too."
fails("looked")
fails("prove")
fails("commits", "no-such-branch", says="no-such-branch")
# README: "An existing other file is not overwritten."
fails("load", "plain.md", says="intents.md")
page = p.read()
(p.dir / "intents.md").unlink()
before = p.files()
fails("load", "nowhere.md", says="nowhere.md")
p.write("intents.md", page)
before = p.files()

# README: "A state file that cannot be read is an error, and is never overwritten." A merge that nobody finished leaves
# the first, a full disk the second, and the third is JSON but no state.
for broken in ("<<<<<<< HEAD\n{}\n=======\n", "", "[]\n"):
    p.write("intents-state.json", broken)
    before = p.files()
    fails("list", says="intents-state.json")
    fails("looked", "shop-1", says="intents-state.json")
    fails("prove", "shop-1", says="intents-state.json")
(p.dir / "intents-state.json").unlink()

p.write("intents.toml", "page = \n")
before = p.files()
fails("check", says="intents.toml")
# README: "An empty marker is an error."
p.write("intents.toml", 'page = "intents.md"\ntests = "tests/*.sh"\nrun = "sh {path}"\n[programs]\ntmux = ""\n')
before = p.files()
fails("tests", says="tmux")
done()

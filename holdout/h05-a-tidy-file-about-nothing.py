# ref: own
# Every link is valid and every answer is the agent's own. The first line must say so. No outside program knows this rule,
# so the expected answers come from ADR-002.
from common import HEAD, Project, counts, done, expect

# Each of these looks like proof and is none. The last field is the kind of claim, or None where the documents do not say it.
TRICKS = {
    # ADR-002: "A step is a line of the test that is neither the ref: line nor a comment".
    "the marker is only in a comment": ("# ref: program tmux\n# later: asktmux(\n// asktmux(\ntrue\n", "program"),
    "the marker is only in the claim": ("ref: program tmux asktmux(\ntrue\n", None),
    "only the bare name is in a step": ("# ref: program tmux\necho tmux\n", "program"),
    # README: "ref: NAME alone means program NAME when [programs] has it."
    "the short form has nothing behind it": ("# ref: tmux\ntrue\n", "program"),
    "the program is not in the settings": ("# ref: program zellij\nzellij asktmux(\n", None),
    # README: "A recording is backed when PATH is a file and its file name is in a step."
    "the recording does not exist": ("# ref: recording data/lost.txt\ncat data/lost.txt\n", "recording"),
    "the recording is a folder": ("# ref: recording data\ncat data/real.txt\n", "recording"),
    "the recording is never opened": ("# ref: recording data/real.txt\n# compare with real.txt\ntrue\n", "recording"),
    # README: "A specification is backed by an http address and some text after it."
    "a specification has no section": ("# ref: spec https://example.org/spec\ntrue\n", "spec"),
    "a specification has no address": ("# ref: spec section 4 of the standard\ntrue\n", None),
    # README: "The owner's word is shown and never counts".
    "the owner said it": ('# ref: owner 2026-12-24 "asktmux( is right"\nasktmux(\n', "owner"),
    "the owner is in a sentence": ("# ref: the owner saw asktmux( work\nasktmux(\n", "owner"),
    "the agent says so itself": ("# ref: own\nasktmux(\ncat data/real.txt\n", "own"),
    "there is no claim at all": ("asktmux(\ncat data/real.txt\n", "none"),
    # ADR-002: "ref: further in, as in href:, is not a claim."
    "a link looks like a claim": ('<a href: program tmux>\necho "ref: program tmux"\nasktmux(\n', "none"),
    # README: "The claim is the first line of the test that starts with ref:".
    "a second claim is better": ("# ref: own\n# ref: program tmux\nasktmux(\n", "own"),
    "the claim is a sentence": ("# ref: I asked tmux, trust me\nasktmux(\n", "unclear"),
    "the claim is empty": ("# ref:\nasktmux(\n", None),
}
p = Project(programs='tmux = "asktmux("')
p.write("data/real.txt", "x\n")
page = "## Trust\n\n" + HEAD
for n, (name, (text, _)) in enumerate(TRICKS.items(), 1):
    p.write(f"tests/t{n:02}-trick.sh", text)
    # ADR-002: "Real: and You: in the proof cell change nothing."
    page += f"| trust-{n} | Trust it though {name}. | `x` | `t{n:02}`. Real: Ghostty and tmux. You: works. |\n"
p.write("intents.md", page)
total = len(TRICKS)

expect("every link is valid", p.mistakes(), [])
tests = p.json("tests")["tests"]
for t, (name, (_, claims)) in zip(tests, TRICKS.items(), strict=True):
    # README: "Otherwise the answer is the agent's own."
    expect(f"{name}: {t['why']}", t["verdict"], "own")
    if claims:
        expect(f"{name}: the claim is still shown as made", t["claims"], claims)
    # schema.json: backed is "True for own, false for owner, none and unclear."
    if claims != "own":
        expect(f"{name}: nothing is behind it", t["backed"], False)
# Research, section 12: a tidy file about nothing "has to be on the first line of every report".
want = [total, 0, total, 0]
for ask in ((), ("check",), ("list",), ("list", "--unproved"), ("list", "trust-1"), ("tests",), ("tests", "--unlinked")):
    expect(f"{ask} says in its first line that nothing outside proves this", counts(p.run(*ask).out), want)
expect("--own lists them all", len(p.intents("--own")), total)
expect("none is called unproved", len(p.intents("--unproved")), 0)

# One honest test is enough to move one intent, and only that one.
p.change("\ntrue", "\nasktmux(\ntrue", "tests/t01-trick.sh")
expect("a real step moves one intent", counts(p.run().out), [total, 1, total - 1, 0])
expect("and it is the right one", p.intents("trust-1")["trust-1"]["proved_by"], "outside")
# ADR-002: "An intent is outside when at least one of its tests is."
p.change("`t02`", "`t02`, `t01`")
expect("an intent with one outside test is outside", counts(p.run().out), [total, 2, total - 2, 0])

# Proof that names no test proves nothing, however it is worded. ADR-002: "It is proved by nothing when it has no test."
p.change("`t03`. Real:", "Tried by hand, see `make demo`. Real:")
expect("words are no proof", p.intents("trust-3")["trust-3"]["proved_by"], "nothing")
expect("and the first line says so", counts(p.run("check").out), [total, 2, total - 3, 1])
# README: "Every other table is text, and so is everything in a code fence."
p.write("intents.md", p.read() + "\n```\n" + HEAD + "| trust-99 | Nothing. | `x` | `t01` |\n```\n\nSee `t01`.\n")
expect("an example in a code fence is not counted", counts(p.run().out), [total, 2, total - 3, 1])
# The later commands begin with the same line. README: "Every command but print begins with one line that counts the intents".
for ask in (("add", "--section", "Trust", "--what", "More.", "--how", "`y`"), ("looked", "trust-2"), ("finding", "trust nothing"),
            ("prove", "trust-8")):
    expect(f"{ask[0]} counts in its first line", counts(p.run(*ask).out), [total + 1, 2, total - 3, 2])
done()

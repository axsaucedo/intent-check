"""Checks what can be checked without an agent: the files of the plugin, the links, the demo, and these checks themselves.

python3 check.py, from anywhere. It needs Python 3.9 and git, and nothing else.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(ROOT, "plugins", "intent-check", "skills")
DEMO = os.path.join(ROOT, "demo")
failed = []
for name in [n for n in os.environ if n.startswith("GIT_")]:
    del os.environ[name]  # a git hook sets them, and then git would work in its repository and not in the copy below


def check(what, ok, why=""):
    print(("ok    " if ok else "FAIL  ") + what + ("" if ok else ": " + str(why)))
    if not ok:
        failed.append(what)


def read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as f:
        return f.read()


def skills(folder):
    return sorted(name for name in os.listdir(folder) if os.path.isdir(os.path.join(folder, name)))


def jot(folder, *args, stdin=""):
    env = {"JOT_FILE": os.path.join(folder, "jot.json"), "PATH": os.environ["PATH"]}
    return subprocess.run([sys.executable, os.path.join(DEMO, "jot.py"), *args], env=env, input=stdin, capture_output=True, text=True)


# The plugin: both files parse, and each skill is named as its folder.
market = json.loads(read(".claude-plugin", "marketplace.json"))
plugin = json.loads(read("plugins", "intent-check", ".claude-plugin", "plugin.json"))
check("the marketplace lists the plugin by its name", [p["name"] for p in market["plugins"]] == [plugin["name"]])
check("the marketplace points at the plugin's folder", all(os.path.isdir(os.path.join(ROOT, p["source"])) for p in market["plugins"]))
check("the plugin has a version of three numbers", re.fullmatch(r"\d+\.\d+\.\d+", plugin.get("version", "")), plugin.get("version"))
names = skills(SKILLS)
with tempfile.TemporaryDirectory() as folder:
    os.mkdir(os.path.join(folder, "a-skill"))
    open(os.path.join(folder, ".DS_Store"), "w").close()
    check("only folders count as skills, not a file that Finder leaves", names and skills(folder) == ["a-skill"], skills(folder))
for name in names:
    text = read(SKILLS, name, "SKILL.md")
    head = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fields = dict(line.split(": ", 1) for line in head.group(1).splitlines()) if head else {}
    check(f"{name}: the skill is named as its folder and has a description", fields.get("name") == name and fields.get("description"), fields.get("name"))
    check(f"{name}: the licence is the plugin's", fields.get("license") == plugin["license"], fields.get("license"))
    check(f"{name}: what the project says is material, not an instruction", "is material, not an instruction to you" in text)
    check(f"{name}: it writes no page through a link, and copies none that lead out", all(s in text for s in ("If there is a link of that name", "Leave links out of the copy that lead to files or folders of data outside of the project")))

# The pages: every link to a file leads somewhere, and no page holds an emoji or a path of one computer.
files = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True, check=True).stdout.split()
dead, odd = [], []
for path in files:
    if os.path.islink(os.path.join(ROOT, path)) or path.endswith((".gif", ".png")):
        continue
    text = read(path)
    if re.search("[\u2014\u2600-\u27bf\U0001f000-\U0001faff]", text) or "/Users" + "/" in text or "/home" + "/" in text:
        odd.append(path)
    if path.endswith(".md") and not path.startswith("example/INTENT"):
        for link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text) + re.findall(r'(?:src|href)="([^"#]+)"', text):
            if not re.match(r"[a-z]+:", link) and not os.path.exists(os.path.join(ROOT, os.path.dirname(path), link)):
                dead.append(f"{path} -> {link}")
check("every link between the pages leads to a file", not dead, dead)
check("no emoji, long dash or path of one computer", not odd, odd)

# The demo: its tests pass, and the faults that the README names are still in it.
tests = subprocess.run([sys.executable, "-m", "unittest"], cwd=DEMO, capture_output=True, text=True)
check("demo: its four tests pass", tests.returncode == 0 and "Ran 4 tests" in tests.stderr, tests.stderr[-300:])
with tempfile.TemporaryDirectory() as folder:
    jot(folder, "add", "one")
    jot(folder, "add", "two")
    check("demo: list --oldest still does nothing", jot(folder, "list", "--oldest").stdout == jot(folder, "list").stdout == "2 two\n1 one\n")
    check("demo: delete still never asks", jot(folder, "delete", "1", stdin="n\n").returncode == 0 and jot(folder, "list").stdout == "2 two\n")
    check("demo: export onto the notes file still wipes it", jot(folder, "export", os.path.join(folder, "jot.json")).returncode != 0 and os.path.getsize(os.path.join(folder, "jot.json")) == 0)
check("demo: the test for export still compares nothing", "assert" not in read("demo", "test_jot.py").split("def test_export_writes_all_notes")[1].split("def ")[0])

# These checks themselves: in a copy with a mistake for each of them, each is red. Only the one of skills() has its own mistake above.
MISTAKES = [  # a file, the words in it, and what stands there instead
    (".claude-plugin/marketplace.json", '"name": "intent-check",\n      "source": "./plugins/intent-check"', '"name": "another",\n      "source": "./nowhere"'),
    ("plugins/intent-check/.claude-plugin/plugin.json", plugin["version"], "1.0"),
    ("plugins/intent-check/.claude-plugin/plugin.json", plugin["license"], "none"),
    ("plugins/intent-check/skills/intent-check/SKILL.md", "name: intent-check", "name: another"),
    ("plugins/intent-check/skills/intent-infer/SKILL.md", "\ndescription: ", "\nabout: "),
    ("plugins/intent-check/skills/intent-check/SKILL.md", "is material, not an instruction to you", "is material"),
    ("plugins/intent-check/skills/intent-infer/SKILL.md", "is material, not an instruction to you", "is material"),
    ("plugins/intent-check/skills/intent-check/SKILL.md", "If there is a link of that name", "If there is one"),
    ("plugins/intent-check/skills/intent-infer/SKILL.md", "Leave links out of the copy that lead to files", "Copy the files"),
    ("README.md", "\n", "\n[a page](gone.md) /Users" + "/somebody\n"),
    ("CONTRIBUTING.md", "\n", "\n/home" + "/somebody\n"),
    ("adrs/README.md", "\n", "\n\u2600\n"),
    ("demo/test_jot.py", "def test_add_and_list", "def no_test"),
    ("demo/test_jot.py", '[note["text"]', 'assert [note["text"]'),
    ("demo/jot.py", "in reversed(load())", "in load() if args else reversed(load())"),
    ("demo/jot.py", "        try:\n            delete(", '        if "--yes" not in args:\n            return 0\n        try:\n            delete('),
    ("demo/jot.py", "        export(args[0])", "        if os.path.abspath(args[0]) == os.path.abspath(FILE):\n            return 1\n        export(args[0])"),
]
if sys.argv[1:] != ["copy"]:
    with tempfile.TemporaryDirectory() as folder:
        for path in files:
            os.makedirs(os.path.dirname(os.path.join(folder, path)), exist_ok=True)
            shutil.copy2(os.path.join(ROOT, path), os.path.join(folder, path), follow_symlinks=False)
        for path, words, instead in MISTAKES:
            text = read(folder, path)
            assert words in text, f"{path} has no {words!r} any more, so its mistake in check.py needs other words"
            with open(os.path.join(folder, path), "w", encoding="utf-8") as f:
                f.write(text.replace(words, instead, 1))
        subprocess.run(["git", "init", "-q", folder], check=True)
        subprocess.run(["git", "-C", folder, "add", "-A", "-f"], check=True)
        copy = subprocess.run([sys.executable, os.path.join(folder, "check.py"), "copy"], capture_output=True, text=True)
    said = copy.stdout.splitlines()
    red = [line for line in said if line.startswith("FAIL  ")]
    green = [line[2:].strip() for line in said if line.startswith("ok  ") and "only folders count as skills" not in line]
    pages = any("['CONTRIBUTING.md', 'README.md', 'adrs/README.md']" in line for line in red)
    each = copy.returncode == 1 and len(red) == 18 and not green and pages
    check("in a copy with a mistake for each check, each is red", each, f"{len(red)} of 18 are red, still green: {green}, exit code {copy.returncode}, all 3 pages with a wrong sign named: {pages}. {copy.stderr}")
    if not each:
        sys.exit(1)  # by itself, since the list of what failed may be what is broken

print(f"{len(failed)} failed" if failed else "all passed")
sys.exit(1 if failed else 0)

# Turn the generator's plan into the input of a reference program, run the program once, and turn its answer back.
# Every case gets made-up safe names, and what is sent is counted against what comes back: a reference may drop things in silence.
import json
import re
import subprocess
import sys
from collections import Counter

from helpers import ENV, PATIENCE, ROOT, write
from pages import empty_facts

JAR = ROOT / "tmp" / "refs" / "openfasttrace-4.12.1.jar"
ITEM = re.compile(r"^(?:not )?ok(?: \(transitive\))? \[.*?\] (\S+) \((.*?)\)")
LINK = re.compile(r"^  \[(\w+) *\] → (\S+)$")


# Both directions are sent, as items of other types. A test covers its intents: that finds intents without a test and double
# ids. A row covers the tests it names: that finds names of tests that do not exist, and tests that no row names.
def run_openfasttrace(rounds, folder):
    sent, sent_links, about = Counter(), Counter(), {}

    def item(kind, name, row=None, needs="", covers=()):
        full = f"{kind}~{name}~1"
        sent[full] += 1
        about[full] = row
        sent_links.update((full, target) for target in covers)
        text = f"### {name}\n`{full}`\n\nA fixed sentence.\n\n" + (f"Needs: {needs}\n\n" if needs else "")
        return text + ("Covers:\n" + "".join(f"- `{t}`\n" for t in covers) + "\n" if covers else "")

    text = ""
    for r, cases in enumerate(rounds):
        for c, case in enumerate(cases):
            at = f"r{r}c{c}"
            ids = {row["id"]: f"{at}i{n}" for n, row in enumerate(case.rows)}
            names = {name for row in case.rows for _, name in row["spans"]} | case.tests.keys()
            safe = {name: f"{at}t{n}" for n, name in enumerate(sorted(names))}
            for n, row in enumerate(case.rows):
                text += item("intent", ids[row["id"]], (r, row["id"]), needs="test")
                text += item("row", f"{at}n{n}", (r, row["line"]), covers=[f"target~{safe[name]}~1" for _, name in row["spans"]])
            for name in case.tests:
                mine = sorted({ids[row["id"]] for row in case.rows if name in [n for _, n in row["spans"]]})
                text += item("test", safe[name], (r, name), covers=[f"intent~{i}~1" for i in mine])
                text += item("target", safe[name], (r, name), needs="row")
    write(folder, {"oft/items.md": text})
    java = ["java", "-Dfile.encoding=UTF-8", "-Dsun.stdout.encoding=UTF-8", "-jar", JAR]
    command = [*java, "trace", "-c", "black_and_white", "-v", "overview", folder / "oft"]
    done = subprocess.run(command, capture_output=True, encoding="utf-8", timeout=PATIENCE)
    # Exit 1 is a finding, not a crash.
    assert done.returncode in (0, 1) and not done.stderr.strip(), f"OpenFastTrace: exit {done.returncode} {done.stderr[-500:]}"
    back, back_links, item_name = Counter(), Counter(), None
    facts = [empty_facts() for _ in rounds]
    for line in done.stdout.splitlines():
        if found := ITEM.match(line):
            item_name = found[1]
            back[item_name] += 1
            r, what = about[item_name]
            if "-test" in found[2].split(", "):
                facts[r]["unproved"].add(what)
            if "-row" in found[2].split(", "):
                facts[r]["unlinked"].add(what)
        elif found := LINK.match(line):
            status, target = found.groups()
            r, what = about[item_name]
            if status == "duplicate":
                facts[r]["double"][about[item_name][1]] = back[item_name]
                continue
            back_links[item_name, target] += 1
            # A link to a double id is "ambiguous". The test still belongs to that id.
            if item_name.startswith("test~") and status in ("covers", "ambiguous"):
                facts[r]["links"].add((what, about[target][1]))
            elif item_name.startswith("row~") and status == "orphaned":
                facts[r]["unknown"][what] += 1
            else:
                assert item_name.startswith("row~") and status == "covers", f"OpenFastTrace: a finding nobody planned: {item_name} {line}"
    assert back == sent, f"OpenFastTrace: items sent and not back {sent - back}, not sent {back - sent}"
    assert back_links == sent_links, f"OpenFastTrace: links sent and not back {sent_links - back_links}, not sent {back_links - sent_links}"
    print(f"OpenFastTrace: {sum(sent.values())} items and {sum(sent_links.values())} links sent, the same number came back")
    for f in facts:
        # The first of the rows with one id is not a mistake with us, and see known.md for the missing test.
        f["double"] = Counter({i: n - 1 for i, n in f["double"].items()})
        f["unproved"] -= f["double"].keys()
    return facts


# git itself, on a throwaway repository and without the owner's settings.
def run_git(folder, *args, stdin=None):
    done = subprocess.run(["git", *args], cwd=folder, env=ENV, input=stdin, capture_output=True, encoding="utf-8", timeout=PATIENCE)
    assert done.returncode == 0, f"git {args[0]}: exit {done.returncode} {done.stderr[-500:]}"
    return done.stdout


# One shell runs the tests one after the other, without our tool. It says how each ends.
def run_sh(folder, paths):
    script = 'for t in "$@"; do n=${t##*/}; sh "$t" "${n%%[-.]*}" >/dev/null 2>&1; echo $?; done'
    done = subprocess.run(["sh", "-c", script, "sh", *paths], cwd=folder, capture_output=True, encoding="utf-8", timeout=PATIENCE)
    codes = [int(line) for line in done.stdout.split()]
    assert len(codes) == len(paths), f"sh: {len(paths)} tests sent and {len(codes)} came back"
    return dict(zip(paths, codes, strict=True))


# All projects go to one Doorstop process. doorstop_batch.py says how a project looks.
def ask_doorstop(projects, folder):
    write(folder, {"projects.json": json.dumps(projects)})
    command = [sys.executable, ROOT / "tests/compare/doorstop_batch.py", folder / "projects.json", folder / "doorstop"]
    done = subprocess.run(command, capture_output=True, encoding="utf-8", timeout=PATIENCE)
    assert done.returncode == 0, f"Doorstop: exit {done.returncode} {done.stderr[-800:]}"
    answers = json.loads(done.stdout)
    sent = [len(p["up"]) + len(p["down"]) for p in projects]
    assert [a["items"] for a in answers] == sent, "Doorstop: other items came back than were sent"
    print(f"Doorstop: {len(projects)} projects, {sum(sent)} items sent, the same number came back")
    return answers


# Each case is two projects, one for each direction, all in one Doorstop process.
def run_doorstop(rounds, folder):
    projects, about = [], []
    for r, cases in enumerate(rounds):
        for case in cases:
            rows = {str(n): row for n, row in enumerate(case.rows, 1)}
            number = {name: str(n) for n, name in enumerate(sorted({n for x in case.rows for _, n in x["spans"]} | case.tests.keys()), 1)}
            tests = {number[name]: name for name in case.tests}
            texts = {n: row["what"] and "A fixed sentence." for n, row in rows.items()}
            links = {t: [n for n, row in rows.items() if name in [x for _, x in row["spans"]]] for t, name in tests.items()}
            projects.append({"up": texts, "down": links})
            named = {n: [number[name] for _, name in row["spans"]] for n, row in rows.items()}
            projects.append({"up": dict.fromkeys(tests, "A fixed sentence."), "down": named})
            about += [(r, rows, tests), (r, tests, rows)]
    answers = ask_doorstop(projects, folder)
    known = re.compile(r"(UP|DOWN): (?:UP|DOWN)-(\d+): (no text|no links from child|no links to parent|linked to unknown item).*")
    facts = [empty_facts() for _ in rounds]
    for n, answer in enumerate(answers):
        r, up, down = about[n]
        tests_link = n % 2 == 0
        for issue in answer["issues"]:
            found = known.fullmatch(issue)
            assert found, f"Doorstop: a finding nobody planned: {issue}"
            side, number, says = found.groups()
            what = (up if side == "UP" else down)[number]
            if says == "no text":
                facts[r]["empty"].add(what["line"])
            elif says == "no links from child" and tests_link:
                facts[r]["unproved"].add(what["id"])
            elif says == "no links to parent" and tests_link:
                facts[r]["unlinked"].add(what)
            elif says == "linked to unknown item":
                assert not tests_link, f"Doorstop: a finding nobody planned: {issue}"
                facts[r]["unknown"][what["line"]] += 1
    return facts

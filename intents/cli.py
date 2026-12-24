"""The commands. Each gives what --json prints and the items that look.py draws for a person."""
import argparse
import hashlib
import json
import os
import re
import shlex
import signal
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from fractions import Fraction
from functools import partial
from pathlib import Path

from . import page as pages
from .config import STATE, keep, read_config, read_text
from .git import history, read_blobs, read_commits
from .look import Item, run_test, show, show_help, show_page
from .page import Problem
from .tests import KINDS, is_test, named_tests, read_tests, test_name

# Words too common to say what a finding is about.
COMMON = set("that this with from your have what when which where then them they into once after before without nothing".split())


@dataclass
class Intent:
    id: str
    line: int
    section: str
    what: str
    how: str
    proof: str
    tests: list
    proved_by: str
    looked: str
    passed: str | None

    def fingerprint(self):
        return hashlib.sha256(f"{self.what}\0{self.how}".encode()).hexdigest()


class Project:
    def __init__(self, config, text):
        self.config = config
        self.read(text)

    def read(self, text):
        config, self.text = self.config, text
        self.intents, self.mistakes = [], []
        self.tests, self.names, doubles = read_tests(config)
        for path, first in doubles:
            self.mistake(path, 1, "double-test", f"{first} has the same name and is used")
        for table in pages.parse(text):
            if not table.has_ids:
                self.mistake(config.page, table.line, "bad-row", "the heads must be Id, any text, How, Proof, with dashes below")
                continue
            for row in table.rows:
                self.read_row(table, row)
        self.mistakes.sort(key=lambda m: (m["path"], m["line"]))

    def mistake(self, path, line, kind, message):
        self.mistakes.append({"path": path, "line": line, "kind": kind, "message": message})

    def read_row(self, table, row):
        wrong = partial(self.mistake, self.config.page, row.line)
        if len(row.cells) != 4:
            return wrong("bad-row", f"{len(row.cells)} cells and not 4")
        if not pages.prints_back(row):
            wrong("bad-row", "would not print back as it was: one space round each cell, a pipe at both ends")
        name, what, how, proof = row.cells
        if first := next((i for i in self.intents if name and i.id == name), None):
            wrong("double-id", f"{name} is also at line {first.line}")
        if not pages.ID.fullmatch(name):
            wrong("bad-id", f"{name} is not a word and a number like tabs-4" if name else "no id")
        for field, value in (("text", what), ("how", how), ("proof", proof)):
            if not value:
                wrong("missing-field", f"the {field} is empty")
        tests, unknown = named_tests(proof, self.tests, self.names, self.config.tests)
        for test in unknown:
            wrong("unknown-test", f"there is no test {test}")
        named = [self.tests[test] for test in tests]
        for test in named:
            if name not in test.intents:
                test.intents.append(name)
        proved_by = "outside" if any(test.verdict == "outside" for test in named) else "own" if named else "nothing"
        passed = min(test.passed for test in named) if named and all(test.passed for test in named) else None
        intent = Intent(name, row.line, table.section, what, how, proof, tests, proved_by, "never", passed)
        if seen := self.config.state["intents"].get(name):
            intent.looked = "current" if seen == intent.fingerprint() else "changed"
        self.intents.append(intent)

    def write(self, text):
        (self.config.root / self.config.page).write_bytes(text.encode())
        self.read(text)

    def keep(self, part, news):
        keep(self.config, part, news, {"intents": {i.id for i in self.intents}, "tests": self.tests})

    def new_ids(self, text):
        """The highest number of every word, to count on from."""
        return pages.highest_ids([text, *history(self.config.root, self.config.page)])


def report(project, args):
    backed = {kind: [test.backed for test in project.tests.values() if test.claims == kind] for kind in KINDS}
    claims = {kind: {"tests": len(of_kind), "backed": sum(of_kind)} for kind, of_kind in backed.items()}
    behind = [(", ", "gap"), ("with something behind it", "dim"), (": ", "gap")]
    facts = [(kind, [(str(n["tests"]), "number"), *behind, (str(n["backed"]), "number")]) for kind, n in claims.items() if n["tests"]]
    return {"claims": claims}, [Item([(f"{len(project.tests)} tests by their claim", "heading"), (":", "gap")], facts, 2)]


def check(project, args):
    return {"mistakes": project.mistakes}, [
        Item([(f"{m['path']}:{m['line']}", "failed"), (": ", "line"), (m["kind"], "text"), (": ", "line"), (m["message"], "dim")])
        for m in project.mistakes]


def the_named(names, things, kind, key):
    for name in names:
        if name not in [getattr(thing, key) for thing in things]:
            raise Problem(f"there is no {kind} {name}")
    return [thing for thing in things if not names or getattr(thing, key) in names]


def list_intents(project, args):
    return show_intents(
        i for i in the_named(args.id, project.intents, "intent", "id")
        if (not args.unproved or i.proved_by == "nothing") and (not args.own or i.proved_by == "own")
        and (not args.changed or i.looked == "changed"))


def show_intents(intents):
    intents = list(intents)
    return {"intents": [asdict(i) for i in intents]}, [
        Item([(i.id, "id"), (": ", "gap"), (i.what, "text")], [
            ("how", [(i.how, "text")]),
            ("proof", [(i.proof, "dim")]),
            ("proved by", [(i.proved_by, i.proved_by), *((f" {test}", "code") for test in i.tests)]),
            ("looked at", [(i.looked, i.looked), (", ", "gap"), ("last passed", "dim"), (": ", "gap"), when(i.passed)]),
        ]) for i in intents]


def when(passed):
    return (passed, "passed") if passed else ("never", "never")


def looked(project, args):
    intents = the_named(args.id, project.intents, "intent", "id")
    if len({i.id for i in intents}) < len(intents):
        raise Problem("two of these intents have the same id")
    project.keep("intents", {i.id: i.fingerprint() for i in intents})
    project.read(project.text)
    return show_intents(the_named(args.id, project.intents, "intent", "id"))


def list_tests(project, args):
    tests = [t for t in the_named(args.name, [*project.tests.values()], "test", "name")
             if not (args.unlinked and t.intents) and not (args.unbacked and t.backed)]
    return {"tests": [asdict(t) for t in tests]}, [
        Item([(t.name, "code"), (": ", "gap"), ("claims ", "dim"), (t.claims, "text"), (", ", "gap"),
              ("counts as ", "dim"), (t.verdict, t.verdict), (": ", "gap"), (t.why, "dim")], [
            ("path", [(t.path, "text")]),
            ("ref", [(t.ref or "none", "text" if t.ref else "dim")]),
            ("intents", [(" ".join(t.intents), "id") if t.intents else ("none", "dim")]),
            ("last passed", [when(t.passed)]),
        ]) for t in tests]


def prove(project, args):
    command = project.config.run
    if bool(args.id) == args.all:
        raise Problem("prove needs either ids or --all")
    if not isinstance(command, str) or not command.strip():
        raise Problem("intents.toml: run is missing or not a text")
    intents = the_named(args.id, project.intents, "intent", "id")
    tests, runs = list(dict.fromkeys(test for intent in intents for test in intent.tests)), []
    for number, test in enumerate(tests, 1):
        values = {"{name}": test, "{path}": project.tests[test].path}
        line = re.sub(r"\{name\}|\{path\}", lambda match, values=values: shlex.quote(values[match[0]]), command)
        start = time.monotonic()
        code = run_test(line, project.config.root, test, f"{number} of {len(tests)}")
        runs.append({"test": test, "passed": code == 0, "exit": code, "seconds": round(time.monotonic() - start, 1)})
        if code == 0:
            # Kept after each test, so that a stop in the middle loses nothing.
            project.keep("tests", {test: datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")})
    unproved = [intent.id for intent in intents if not intent.tests]
    return {"runs": runs, "unproved": unproved}, [
        *(Item([(run["test"], "code"), (": ", "gap"), ("passed", "passed") if run["passed"] else ("failed", "failed"), (", ", "gap"),
                (f"exit {run['exit']}", "dim"), (", ", "gap"), (f"{run['seconds']} s", "dim")]) for run in runs),
        *(Item([(name, "id"), (": ", "gap"), ("no test", "never")]) for name in unproved)]


def commits(project, args):
    config, found = project.config, read_commits(project.config.root, args.rev)
    changes = [change for commit in found for change in commit["changes"]]
    # The page may still name a test that is gone, so the tests these commits changed are looked up too.
    names = project.names | {path: test_name(path) for paths, *_ in changes for path in paths if is_test(path, config.tests)}
    proofs = [(i.id, set(named_tests(i.proof, set(names.values()), names, config.tests)[0])) for i in project.intents]
    blobs = [blob for paths, *pair in changes if paths[-1] == config.page for blob in pair]
    ids = {blob: dict.fromkeys(pages.ids(text)) for blob, text in zip(blobs, read_blobs(config.root, blobs), strict=True)}
    known, shown, items = dict.fromkeys(i.id for i in project.intents), [], []
    for commit in found:
        asked = dict.fromkeys(re.findall(r"[^,\s]+", " ".join(re.findall(r"^Intent:(.*)", commit["message"], re.M))))
        # Also when the row is not in the page now: seen from main, the rows of a topic branch are what one asks about.
        added = [name for paths, old, new in commit["changes"] if paths[-1] == config.page for name in ids[new] if name not in ids[old]]
        # The old name of the page is no code either.
        files = {path for paths, *_ in commit["changes"] if paths[-1] != config.page for path in paths}
        code = files - set(names) - {STATE, "intents.toml"}
        tests = {names[path] for path in files if path in names}
        intents = {
            "named": [name for name in asked if name in known], "unknown": [name for name in asked if name not in known],
            "linked": list(dict.fromkeys(name for name, proof in proofs if proof & tests)),
            "added_with_code": added if code else []}
        if args.none and (intents["named"] or intents["linked"]):
            continue
        shown.append({"sha": commit["sha"], "subject": commit["subject"], **intents})
        items.append(Item(
            [(commit["sha"][:8], "code"), (commit["sha"][8:], "line"), (" ", "gap"), (commit["subject"], "text")],
            [(how.replace("_", " "), [(" ".join(some), "text" if how == "unknown" else "id")]) for how, some in intents.items() if some]))
    return {"commits": shown}, items


def finding(project, args):
    def words(text):
        return set(re.findall(r"[^\W\d_]{4,}", text.lower())) - COMMON

    of_intents = [words(f"{i.what} {i.how}") for i in project.intents]
    count = Counter(word for found in of_intents for word in found)
    wanted, best = words(args.text), []
    for intent, found in zip(project.intents, of_intents, strict=True):
        if len(shared := sorted(wanted & found)) >= 2:
            # As fractions, or two equal scores could differ in the last digit and leave the order of the page.
            best.append((sum(Fraction(1, count[word]) for word in shared), intent, shared))
    best = sorted(best, key=lambda candidate: -candidate[0])[:5]
    return {"candidates": [{"id": i.id, "what": i.what, "score": float(score), "words": shared} for score, i, shared in best]}, [
        Item([(i.id, "id"), (": ", "gap"), (i.what, "text")], [(f"score {float(score):.2f}", [(" ".join(shared), "dim")])])
        for score, i, shared in best] or [Item([("none", "dim")])]


def add(project, args):
    what, how, proof = (value.strip(" \t") for value in (args.what, args.how, args.proof))
    if not (what and how and proof) or any(c in what + how + proof for c in "\r\n"):
        raise Problem("the text, the how and the proof are each one line and not empty")
    text, line = pages.with_intent(project.text, args.section, what, how, proof, project.new_ids(project.text))
    project.write(text)
    intent = next(i for i in project.intents if i.line == line)
    return {"intent": asdict(intent)}, [Item([(intent.id, "id")])]


def load(project, args):
    page = project.config.page
    target = project.config.root / page
    if target.exists() and not (Path(args.source).exists() and target.samefile(args.source)):
        raise Problem(f"{page} exists and is not overwritten")
    text = read_text(args.source)
    text, added = pages.with_ids(text, args.source, project.new_ids(text))
    if not added:
        raise Problem(f"{args.source} has no table without ids that ends in How and Proof")
    project.write(text)
    return {"page": page, "added": added}, [Item([(f"{added} intents got an id in ", "text"), (page, "code")])]


def print_page(project, args):
    return {"page": pages.without_ids(project.text) if args.plain else project.text}, []


COMMANDS = {
    None: report, "check": check, "list": list_intents, "tests": list_tests, "looked": looked, "prove": prove,
    "commits": commits, "finding": finding,
    "add": add, "load": load, "print": print_page,
}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Problem(message)

    def print_help(self, file=None):
        show_help(self.format_help())


def read_arguments():
    parser = Parser(prog="intents", allow_abbrev=False, description="What a project is supposed to do, and what proves it.")
    parser.add_argument("--json", action="store_true", help="print one object as in schema.json")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")

    def command(name, text, *positional, nargs=None, **flags):
        sub = commands.add_parser(name, help=text, description=text, allow_abbrev=False)
        # Without a default of its own, or it would undo a --json before the name.
        sub.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        for argument in positional:
            sub.add_argument(argument, nargs=nargs, metavar=argument.upper())
        for flag, meaning in flags.items():
            sub.add_argument(f"--{flag}", action="store_true", help=meaning)
        return sub

    command("check", "print every mistake")
    command("list", "list intents", "id", nargs="*", unproved="those no test proves", own="those only the agent's own answers prove",
            changed="those whose text changed since somebody looked at their proof")
    command("tests", "list tests with their claim and their intents", "name", nargs="*", unlinked="those no intent names",
            unbacked="those whose claim has nothing behind it")
    sub = command("add", "add an intent and print its id")
    for name, text in (("section", "the heading above the table"), ("what", "what you can do, and why"), ("how", "how to do it")):
        sub.add_argument(f"--{name}", required=True, metavar="TEXT", help=text)
    sub.add_argument("--proof", default="None.", metavar="TEXT", help="the tests that prove it, in code marks")
    command("load", "give an id to each row of a page without them", "source")
    command("commits", "say which intents a commit or a range belongs to", "rev", none="those that belong to none")
    command("finding", "suggest intents a finding may belong to", "text")
    command("looked", "note that somebody looked at the proof of these intents as their text is now", "id", nargs="+")
    command("prove", "run the tests of these intents and keep when each last passed", "id", nargs="*", all="of all intents")
    command("print", "print the page", plain="leave out the ids")
    args, rest = parser.parse_known_args()
    if rest:
        raise Problem(f"unknown argument {rest[0]}")
    return args


def run():
    args = read_arguments()
    config = read_config()
    # load is the one command for which there is no page yet.
    project = Project(config, "" if args.command == "load" else read_text(config.root / config.page))
    data, items = COMMANDS[args.command](project, args)
    proved_by = Counter(intent.proved_by for intent in project.intents)
    summary = {"intents": len(project.intents), **{kind: proved_by[kind] for kind in ("outside", "own", "nothing")}}
    if args.json:
        print(json.dumps({"command": args.command or "report", "summary": summary, **data}, ensure_ascii=False, indent=1))
    elif args.command == "print":
        show_page(data["page"])
    else:
        show(summary, items)
    return int(bool(data.get("mistakes") or data.get("unproved") or any(not run["passed"] for run in data.get("runs", ()))))


def main():
    # So that a pipe into head ends quietly.
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    try:
        return run()
    except (Problem, OSError) as error:
        print("intents:", " ".join(str(error).split()), file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        # look.py has put the terminal back by now. The tool ends the way ctrl-c ends any program.
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        os.kill(os.getpid(), signal.SIGINT)


if __name__ == "__main__":
    sys.exit(main())

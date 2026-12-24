"""The commands. Each gives what --json prints and the lines for a person."""
import argparse
import json
import signal
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

from . import page as pages
from .git import history
from .page import Problem
from .tests import KINDS, named_tests, read_config, read_tests, read_text

NOT_BUILT = ("commits", "finding", "looked", "prove")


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
    looked: str = "never"
    passed: str | None = None


class Project:
    def __init__(self, config, text):
        self.config, self.text = config, text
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
        def wrong(kind, message):
            self.mistake(self.config.page, row.line, kind, message)

        if len(row.cells) != 4:
            return wrong("bad-row", f"{len(row.cells)} cells and not 4")
        if not pages.prints_back(row):
            wrong("bad-row", "would not print back as it was: one space round each cell, a pipe at both ends")
        name, what, how, proof = row.cells
        first = next((i for i in self.intents if name and i.id == name), None)
        if first:
            wrong("double-id", f"{name} is also at line {first.line}")
        if not pages.ID.fullmatch(name):
            wrong("bad-id", f"{name} is not a word and a number like tabs-4" if name else "no id")
        for field, value in (("text", what), ("how", how), ("proof", proof)):
            if not value:
                wrong("missing-field", f"the {field} is empty")
        tests, unknown = named_tests(proof, self.tests, self.names, self.config.tests)
        for test in unknown:
            wrong("unknown-test", f"there is no test {test}")
        for test in tests:
            if name not in self.tests[test].intents:
                self.tests[test].intents.append(name)
        verdicts = {self.tests[test].verdict for test in tests}
        proved_by = "outside" if "outside" in verdicts else "own" if tests else "nothing"
        self.intents.append(Intent(name, row.line, table.section, what, how, proof, tests, proved_by))

    def summary(self):
        count = {kind: sum(i.proved_by == kind for i in self.intents) for kind in ("outside", "own", "nothing")}
        return {"intents": len(self.intents), **count}


def report(project, args):
    claims = {kind: {"tests": 0, "backed": 0} for kind in KINDS}
    for test in project.tests.values():
        claims[test.claims]["tests"] += 1
        claims[test.claims]["backed"] += test.backed
    lines = [f"{len(project.tests)} tests by their claim:"]
    lines += [f"  {kind}: {n['tests']}, with something behind it: {n['backed']}" for kind, n in claims.items() if n["tests"]]
    return {"claims": claims}, lines


def check(project, args):
    return {"mistakes": project.mistakes}, ["{path}:{line}: {kind}: {message}".format(**m) for m in project.mistakes]


def the_named(wanted, things, key, kind):
    known = {key(thing) for thing in things}
    for name in wanted:
        if name not in known:
            raise Problem(f"there is no {kind} {name}")
    return [thing for thing in things if not wanted or key(thing) in wanted]


def list_intents(project, args):
    if args.changed:
        raise Problem("list --changed is not built yet")
    intents = the_named(args.id, project.intents, lambda i: i.id, "intent")
    if args.unproved:
        intents = [i for i in intents if i.proved_by == "nothing"]
    if args.own:
        intents = [i for i in intents if i.proved_by == "own"]
    lines = [f"{i.id}: {i.what}\n    how: {i.how}\n    proof: {i.proof}\n    proved by: {' '.join([i.proved_by, *i.tests])}"
             for i in intents]
    return {"intents": [asdict(i) for i in intents]}, lines


def list_tests(project, args):
    tests = the_named(args.name, list(project.tests.values()), lambda t: t.name, "test")
    if args.unlinked:
        tests = [t for t in tests if not t.intents]
    if args.unbacked:
        tests = [t for t in tests if not t.backed]
    lines = [f"{t.name}: claims {t.claims}, counts as {t.verdict}: {t.why}\n    path: {t.path}\n    ref: {t.ref or 'none'}\n"
             f"    intents: {' '.join(t.intents) or 'none'}" for t in tests]
    return {"tests": [asdict(t) for t in tests]}, lines


def write(config, text):
    (config.root / config.page).write_bytes(text.encode())
    return Project(config, text)


def add(config, args):
    if any(c in value for value in (args.what, args.how, args.proof) for c in "\r\n"):
        raise Problem("a cell of a table is one line")
    what, how, proof = (value.strip(" \t") for value in (args.what, args.how, args.proof))
    if not (what and how and proof):
        raise Problem("the text, the how and the proof cannot be empty")
    text = read_text(config.root / config.page)
    highest = pages.highest_ids([text, *history(config.root, config.page)])
    text, line = pages.with_intent(text, args.section, what, how, proof, highest)
    project = write(config, text)
    intent = next(i for i in project.intents if i.line == line)
    return project, {"intent": asdict(intent)}, [intent.id]


def load(config, args):
    target = config.root / config.page
    if target.exists() and not (Path(args.source).exists() and target.samefile(args.source)):
        raise Problem(f"{config.page} exists and is not overwritten")
    text = read_text(args.source)
    highest = pages.highest_ids([text, *history(config.root, config.page)])
    text, added = pages.with_ids(text, args.source, highest)
    if not added:
        raise Problem(f"{args.source} has no table without ids that ends in How and Proof")
    return write(config, text), {"page": config.page, "added": added}, [f"{added} intents got an id in {config.page}"]


def print_page(project, args):
    text = pages.without_ids(project.text) if args.plain else project.text
    return {"page": text}, text


COMMANDS = {None: report, "check": check, "list": list_intents, "tests": list_tests, "print": print_page}
CHANGES = {"add": add, "load": load}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Problem(message)


def read_arguments():
    parser = Parser(prog="intents", allow_abbrev=False, description="What a project is supposed to do, and what proves it.")
    parser.add_argument("--json", action="store_true", help="print one object as in schema.json")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")

    def command(name, text):
        sub = commands.add_parser(name, help=text, description=text, allow_abbrev=False)
        # Without a default of its own, or it would undo a --json before the name.
        sub.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        return sub

    command("check", "print every mistake")
    sub = command("list", "list intents")
    sub.add_argument("id", nargs="*", metavar="ID")
    sub.add_argument("--unproved", action="store_true", help="those no test proves")
    sub.add_argument("--own", action="store_true", help="those only the agent's own answers prove")
    sub.add_argument("--changed", action="store_true", help="not built yet")
    sub = command("tests", "list tests with their claim and their intents")
    sub.add_argument("name", nargs="*", metavar="NAME")
    sub.add_argument("--unlinked", action="store_true", help="those no intent names")
    sub.add_argument("--unbacked", action="store_true", help="those whose claim has nothing behind it")
    sub = command("add", "add an intent and print its id")
    for name, text in (("section", "the heading above the table"), ("what", "what you can do, and why"), ("how", "how to do it")):
        sub.add_argument(f"--{name}", required=True, metavar="TEXT", help=text)
    sub.add_argument("--proof", default="None.", metavar="TEXT", help="the tests that prove it, in code marks")
    command("load", "give an id to each row of a page without them").add_argument("source", metavar="SOURCE")
    command("print", "print the page").add_argument("--plain", action="store_true", help="leave out the ids")
    for name in NOT_BUILT:
        command(name, "not built yet")
    args, rest = parser.parse_known_args()
    if args.command in NOT_BUILT:
        raise Problem(f"{args.command} is not built yet")
    if rest:
        raise Problem(f"unknown argument {rest[0]}")
    return args


def run():
    args = read_arguments()
    config = read_config()
    if args.command in CHANGES:
        project, data, lines = CHANGES[args.command](config, args)
    else:
        project = Project(config, read_text(config.root / config.page))
        data, lines = COMMANDS[args.command](project, args)
    summary = project.summary()
    if args.json:
        print(json.dumps({"command": args.command or "report", "summary": summary, **data}, ensure_ascii=False, indent=1))
    elif args.command == "print":
        sys.stdout.write(lines)
    else:
        print("{intents} intents: {outside} proved by something outside, {own} only by the agent's own answers, {nothing} by nothing"
              .format(**summary))
        for line in lines:
            print(line)
    return int(args.command == "check" and bool(project.mistakes))


def main():
    # So that a pipe into head ends quietly.
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    try:
        return run()
    except (Problem, OSError) as error:
        print("intents:", " ".join(str(error).split()), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

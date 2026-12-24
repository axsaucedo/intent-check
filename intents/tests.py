"""The tests: their files, where each says its answer comes from, and which of them a proof names."""
import glob
import os
import re
from dataclasses import dataclass
from fnmatch import fnmatchcase

KINDS = ("program", "recording", "spec", "owner", "own", "none", "unclear")
REF = re.compile(r"\s*(?:(?:#+|//+)\s*)*ref:(.*)")
SPAN = r"(?<!`)(`+)(?!`)(.+?)(?<!`)\%d(?!`)"
NAMED = re.compile(SPAN % 1 + r"(?:\s+to\s+" + SPAN % 3 + ")?")


@dataclass
class Test:
    name: str
    path: str
    ref: str | None
    claims: str
    backed: bool
    why: str
    verdict: str
    intents: list
    passed: str | None


def read_tests(config):
    """The tests by name, the name for each path, and the pairs of files with one name."""
    tests, names, doubles = {}, {}, []
    found = glob.glob(config.tests, root_dir=config.root, recursive=True)
    for path in sorted(path for path in found if (config.root / path).is_file()):
        name = names[path] = test_name(path)
        if name in tests:
            doubles.append((path, tests[name].path))
        else:
            text = (config.root / path).read_bytes().decode("utf-8", "replace")
            tests[name] = Test(name, path, *judge(text.split("\n"), config), [], config.state["tests"].get(name))
    return tests, names, doubles


def test_name(path):
    return re.split("[-.]", os.path.basename(path))[0]


def is_test(path, pattern):
    """Whether glob would find this path if the file were there. It may be gone since."""
    def fits(parts, patterns):
        if not parts or not patterns:
            return not parts and set(patterns) <= {"**"}
        deep, hidden = patterns[0] == "**", parts[0].startswith(".") and not patterns[0].startswith(".")
        return (deep and fits(parts, patterns[1:])) or (
            not hidden and fnmatchcase(parts[0], patterns[0]) and fits(parts[1:], patterns if deep else patterns[1:]))

    return fits(path.split("/"), pattern.split("/"))


def judge(lines, config):
    """What the test claims, and whether a script can find something behind it (ADR-002)."""
    claims = [match[1].strip() for line in lines if (match := REF.match(line))]
    steps = [line for line in lines if not REF.match(line) and not line.lstrip().startswith(("#", "//"))]
    ref = claims[0] if claims else None
    kind, backed, why = weigh(ref, steps, config)
    return ref, kind, backed, why, "outside" if backed and kind != "own" else "own"


def weigh(ref, steps, config):
    if ref is None:
        return "none", False, "no line that starts with ref:"
    if ref == "own":
        return "own", True, "the agent's own answer needs nothing"
    kind, rest = (ref.split(None, 1) + ["", ""])[:2]
    if ref in config.programs and not (kind == "program" and rest):
        kind, rest = "program", ref
    if re.match(r"the owner\b", ref) or (kind == "owner" and rest):
        return "owner", False, "a wish is not an expected answer"
    if kind == "spec" and rest:
        backed = bool(re.search(r"https?://\S+\s+\S", rest))
        return kind, backed, "an address and a section" if backed else "an address and a section are needed"
    if kind == "program" and rest:
        sign, missing = config.programs.get(rest), f"intents.toml has no program {rest}"
    elif kind == "recording" and rest:
        sign, missing = os.path.basename(rest) if (config.root / rest).is_file() else None, f"there is no file {rest}"
    else:
        return "unclear", False, "not a claim this tool knows"
    backed = sign is not None and any(sign in step for step in steps)
    return kind, backed, missing if sign is None else f"{'a' if backed else 'no'} step has {sign}"


def named_tests(proof, tests, names, pattern):
    """The tests a proof names, and what looks like a test there but is none."""
    fixed = re.split(r"[*?[]", pattern)[0]
    known = {name: name for name in tests} | names
    found, unknown = [], []
    for match in NAMED.finditer(proof):
        spans = [span.strip() for span in (match[2], match[4]) if span]
        ends = [known[span] for span in spans if span in known]
        # Two code spans with "to" between them are a range as soon as one is, or looks like, a test.
        if not ends and not any(re.fullmatch("[a-z]+[0-9]+[a-z0-9]*", s) or (fixed and s.startswith(fixed)) for s in spans):
            continue
        unknown += [span for span in spans if span not in known]
        if len(ends) == 2 and ends[0] <= ends[1]:
            ends = sorted(name for name in tests if ends[0] <= name <= ends[1])
        elif len(ends) == 2:
            unknown.append(" to ".join(spans))
        found += ends
    return list(dict.fromkeys(found)), list(dict.fromkeys(unknown))

"""The tests: their files, where each says its answer comes from, and which of them a proof names."""
import glob
import os
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .page import Problem

KINDS = ("program", "recording", "spec", "owner", "own", "none", "unclear")
REF = re.compile(r"\s*(?:(?:#+|//+)\s*)*ref:(.*)")
SPAN = r"(?<!`)(`+)(?!`)(.+?)(?<!`)\%d(?!`)"
NAMED = re.compile(SPAN % 1 + r"(?:\s+to\s+" + SPAN % 3 + ")?")


@dataclass
class Config:
    root: Path
    page: str
    tests: str
    run: str
    programs: dict


@dataclass
class Test:
    name: str
    path: str
    ref: str | None
    claims: str
    backed: bool
    why: str
    verdict: str
    intents: list = field(default_factory=list)
    passed: str | None = None


def read_text(path):
    try:
        # Not read_text: that would turn the line ends of Windows into others.
        return Path(path).read_bytes().decode()
    except UnicodeDecodeError:
        raise Problem(f"{path} is not UTF-8") from None


def read_config():
    here = Path.cwd()
    root = next((p for p in (here, *here.parents) if (p / "intents.toml").is_file()), None)
    if not root:
        raise Problem("no intents.toml in this folder or above it")
    try:
        data = tomllib.loads(read_text(root / "intents.toml"))
    except tomllib.TOMLDecodeError as error:
        raise Problem(f"intents.toml: {error}") from None
    for key in ("page", "tests"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise Problem(f"intents.toml: {key} is missing or not a text")
    programs = data.get("programs", {})
    if not isinstance(programs, dict):
        raise Problem("intents.toml: programs is not a table")
    for name, marker in programs.items():
        if not isinstance(marker, str) or not marker.strip():
            raise Problem(f"intents.toml: the marker of the program {name} is empty or not a text")
    page, tests = (os.path.relpath(root / data[key], root) for key in ("page", "tests"))
    return Config(root, page, tests, data.get("run", ""), programs)


def read_tests(config):
    """The tests by name, the name for each path, and the pairs of files with one name."""
    tests, names, doubles = {}, {}, []
    for path in sorted(glob.glob(config.tests, root_dir=config.root, recursive=True)):
        if not (config.root / path).is_file():
            continue
        name = re.split("[-.]", os.path.basename(path))[0]
        names[path] = name
        if name in tests:
            doubles.append((path, tests[name].path))
        else:
            text = (config.root / path).read_bytes().decode("utf-8", "replace")
            tests[name] = Test(name, path, *judge(text.split("\n"), config))
    return tests, names, doubles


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
    if kind != "program" or not rest:
        if ref in config.programs:
            kind, rest = "program", ref
    if re.match(r"the owner\b", ref) or (kind == "owner" and rest):
        return "owner", False, "a wish is not an expected answer"
    if kind == "program" and rest:
        marker = config.programs.get(rest)
        if marker is None:
            return kind, False, f"intents.toml has no program {rest}"
        if any(marker in step for step in steps):
            return kind, True, f"a step has {marker}"
        return kind, False, f"no step has {marker}"
    if kind == "recording" and rest:
        if not (config.root / rest).is_file():
            return kind, False, f"there is no file {rest}"
        name = os.path.basename(rest)
        if any(name in step for step in steps):
            return kind, True, f"a step has {name}"
        return kind, False, f"no step has {name}"
    if kind == "spec" and rest:
        if re.search(r"https?://\S+\s+\S", rest):
            return kind, True, "an address and a section"
        return kind, False, "an address and a section are needed"
    return "unclear", False, "not a claim this tool knows"


def named_tests(proof, tests, names, pattern):
    """The tests a proof names, and what looks like a test there but is none."""
    fixed = re.split(r"[*?[]", pattern)[0]
    found, unknown = [], []

    def looks(span):
        return bool(re.fullmatch("[a-z]+[0-9]+[a-z0-9]*", span) or (fixed and span.startswith(fixed)))

    for match in NAMED.finditer(proof):
        spans = [span.strip() for span in (match[2], match[4]) if span]
        ends = [names.get(span, span if span in tests else None) for span in spans]
        # Two code spans with "to" between them are a range as soon as one is, or looks like, a test.
        if not any(end or looks(span) for end, span in zip(ends, spans, strict=True)):
            continue
        unknown += [span for end, span in zip(ends, spans, strict=True) if not end]
        if len(ends) == 2 and all(ends) and ends[0] <= ends[1]:
            found += sorted(name for name in tests if ends[0] <= name <= ends[1])
            continue
        found += [end for end in ends if end]
        if all(ends) and len(ends) == 2:
            unknown.append(" to ".join(spans))
    return list(dict.fromkeys(found)), list(dict.fromkeys(unknown))

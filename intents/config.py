"""What the project keeps beside its page: intents.toml, which people write, and intents-state.json, which the tool writes."""
import json
import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .page import Problem

STATE = "intents-state.json"


@dataclass
class Config:
    root: Path
    page: str
    tests: str
    run: str
    programs: dict
    state: dict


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
    return Config(root, page, tests, data.get("run", ""), programs, read_state(root))


def read_state(root):
    """For each intent the text somebody looked at, as a hash, and for each test when it last passed."""
    if not (root / STATE).exists():
        return {"intents": {}, "tests": {}}
    try:
        state = json.loads(read_text(root / STATE))
    except ValueError as error:
        raise Problem(f"{STATE}: {error}") from None
    parts = state.values() if isinstance(state, dict) and set(state) == {"intents", "tests"} else [None]
    if not all(isinstance(part, dict) and all(isinstance(value, str) for value in part.values()) for part in parts):
        raise Problem(f"{STATE} does not hold what this tool writes")
    return state


def keep(config, part, news, known):
    """Write the state with the news and without what is not known any more."""
    # Read again, since a proof can take long and somebody may have noted something meanwhile.
    state = read_state(config.root)
    state[part].update(news)
    config.state = {part: {k: v for k, v in kept.items() if k in known[part]} for part, kept in state.items()}
    new = config.root / f"{STATE}.new"
    new.write_text(json.dumps(config.state, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    new.replace(config.root / STATE)

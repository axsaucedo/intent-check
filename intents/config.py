"""What the project keeps beside its page: intents.toml, which people write, and intents-state.json, which the tool writes."""
import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .page import Problem


@dataclass
class Config:
    root: Path
    page: str
    tests: str
    run: str
    programs: dict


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

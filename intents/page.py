"""The page: tables of intents in Markdown. Reading finds the rows, writing changes single lines and no others."""
import re
from dataclasses import dataclass

ID = re.compile(r"([a-z]+)-([1-9][0-9]*)")
HEADING = re.compile(r" {0,3}#{1,6}[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$")
UNDERLINE = re.compile(r" {0,3}(=+|-+)[ \t]*$")
FENCE = re.compile(r" {0,3}(`{3,}(?=[^`]*$)|~{3,})")
# In Markdown a table goes on until an empty line or one of these, so a row that lost its pipes is still seen.
OTHER_BLOCK = re.compile(r" {0,3}(#{1,6}[ \t]|`{3}|~{3}|>|<|[-*+][ \t]|\d+[.)][ \t]|([-*_][ \t]*){3,}$)")
PIPE = re.compile(r"(?<!\\)\|")


class Problem(Exception):
    """A command that cannot be carried out. Its text is for the person."""


@dataclass
class Row:
    line: int
    text: str
    cells: list


@dataclass
class Table:
    section: str
    heading: int
    line: int
    heads: list
    rows: list
    # False for a head with no line of dashes below it. Markdown shows that as text, and its intents would go unseen.
    whole: bool

    @property
    def has_ids(self):
        return self.whole and len(self.heads) == 4 and self.heads[0] == "Id"


def cells(line):
    parts = PIPE.split(line.strip(" \t"))
    if len(parts) > 1 and not parts[0]:
        parts = parts[1:]
    if len(parts) > 1 and not parts[-1]:
        parts = parts[:-1]
    return [p.strip(" \t").replace(r"\|", "|") for p in parts]


def show(values):
    return "| " + " | ".join(v.replace("|", r"\|") for v in values) + " |"


def prints_back(row):
    # An empty cell is written with one space or two. Both are fine.
    one, two = (re.sub(r"(?<!\\)\|  (?=\|)", "| ", text) for text in (row.text, show(row.cells)))
    return one == two


def parse(text):
    """The tables whose last two heads are How and Proof."""
    lines = [line.removesuffix("\r") for line in text.split("\n")]
    tables, section, heading, fence, paragraph = [], "", 0, "", ""
    number = 0
    while number < len(lines):
        line = lines[number]
        number += 1  # from here on the number of this line, counted from 1
        before, paragraph = paragraph, ""
        if fence:
            if re.fullmatch(rf" {{0,3}}{fence[0]}{{{len(fence)},}}[ \t]*", line):
                fence = ""
        elif match := FENCE.match(line):
            fence = match[1]
        elif match := HEADING.match(line):
            section, heading = match[1], number
        elif before and UNDERLINE.match(line):
            section, heading = before, number
        elif "|" in line and not line.startswith(("    ", "\t")):
            heads, below, rows = cells(line), cells(lines[number]) if number < len(lines) else [], []
            whole = len(heads) == len(below) and all(re.fullmatch(":?-+:?", c) for c in below)
            if whole:
                number += 1
                while number < len(lines) and lines[number].strip() and not OTHER_BLOCK.match(lines[number]):
                    rows.append(Row(number + 1, lines[number], cells(lines[number])))
                    number += 1
            if heads[-2:] == ["How", "Proof"] and (whole or line.lstrip().startswith("|")):
                tables.append(Table(section, heading, number - len(rows) - whole, heads, rows, whole))
        elif not OTHER_BLOCK.match(line):
            paragraph = line.strip()
    return tables

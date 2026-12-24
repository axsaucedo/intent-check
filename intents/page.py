"""The page: tables of intents in Markdown. Reading finds the rows, writing changes single lines and no others."""
import re
import subprocess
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


def without_ids(text):
    lines = text.split("\n")
    for table in parse(text):
        if table.has_ids:
            # A row with the wrong number of cells only loses its first one when that is an id.
            rows = [row.line for row in table.rows if len(row.cells) == 4 or ID.fullmatch(row.cells[0])]
            for number in (table.line, table.line + 1, *rows):
                lines[number - 1] = re.sub(r"^([ \t]*)\|?.*?(?<!\\)(?=\|)", r"\1", lines[number - 1], count=1)
    return "\n".join(lines)


def with_ids(text, source, highest):
    """The text with an id for every row of the tables that have none, and how many it gave."""
    lines, added = text.split("\n"), 0

    def put_first(number, cell):
        indent, _, rest = lines[number - 1].partition("|")
        if indent.strip():
            raise Problem(f"{source}:{number}: the row does not begin with a pipe")
        lines[number - 1] = f"{indent}{cell}|{rest}"

    for table in parse(text):
        if not table.whole or len(table.heads) != 3 or table.heads[0] == "Id":
            continue
        put_first(table.line, "| Id ")
        put_first(table.line + 1, "|---")
        for row in table.rows:
            if len(row.cells) != 3:
                raise Problem(f"{source}:{row.line}: the row has {len(row.cells)} cells and not 3")
            put_first(row.line, f"| {next_id(first_word(table.section), highest)} ")
            added += 1
    return "\n".join(lines), added


def with_intent(text, section, what, how, proof, highest):
    """The text with one more row at the end of the section's table, and the line of that row."""
    tables = [table for table in parse(text) if table.has_ids and table.section == section]
    if not tables:
        raise Problem(f"there is no table of intents right below a heading {section}")
    if len(tables) > 1:
        raise Problem(f"there are {len(tables)} tables of intents below {section}, and only you know which one is meant")
    table = tables[0]
    ids = [match for row in table.rows if (match := ID.fullmatch(row.cells[0]))]
    word = ids[-1][1] if ids else first_word(section)
    lines = text.split("\n")
    last = table.line + 1 + len(table.rows)
    row = show([next_id(word, highest), what, how, proof])
    if lines[table.line - 1].endswith("\r"):
        # The last line of a file may have no line end. Then the new row has none either.
        row += "\r" * lines[last - 1].endswith("\r")
        lines[last - 1] = lines[last - 1].removesuffix("\r") + "\r"
    lines.insert(last, row)
    return "\n".join(lines), last + 1


def first_word(heading):
    # An id has only the letters a to z, so a word with any other letter cannot start one.
    words = re.findall(r"[^\W\d_]+", heading.lower())
    return next((w for w in words if re.fullmatch("[a-z]+", w) and w not in ("a", "an", "the")), "intent")


def next_id(word, highest):
    highest[word] = highest.get(word, 0) + 1
    return f"{word}-{highest[word]}"


def highest_ids(texts):
    highest = {}
    for text in texts:
        for table in parse(text):
            for row in table.rows if table.has_ids else ():
                if match := ID.fullmatch(row.cells[0]):
                    highest[match[1]] = max(highest.get(match[1], 0), int(match[2]))
    return highest


def history(root, page):
    """Every version of the page git knows of, so that the number of a deleted intent is never given again."""
    def git(*args, **more):
        return subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", *args], capture_output=True, **more)

    try:
        # -m and --full-history also show what a merge or a merged branch had and dropped.
        log = git("log", "--follow", "-m", "--full-history", "--no-show-signature", "--format=%x00%H", "--name-only", "--", page)
    except FileNotFoundError:
        return []
    if log.returncode:
        return []  # no repository, or no commit in it yet
    versions = set()
    for commit in log.stdout.split(b"\0")[1:]:
        sha, *paths = commit.split(b"\n")
        versions |= {sha + b":" + path for path in paths if path}
    blobs, texts = git("cat-file", "--batch", input=b"\n".join(sorted(versions)) + b"\n").stdout, {}
    while blobs:
        head, _, blobs = blobs.partition(b"\n")
        if not head.endswith(b" missing"):
            size = int(head.split()[-1])
            texts[head] = blobs[:size].decode("utf-8", "replace")
            blobs = blobs[size + 1:]
    return texts.values()

# Random small projects with planted mistakes. The plan is made first and the page is printed from it, so the right
# answer is known without asking our tool. All cases of a round stand in one page: each has its own word, and so its own ids and tests.
import copy
import random
from collections import Counter

from helpers import HEAD, TESTS

PLANTED = ("double id", "unknown test", "unknown path", "empty text", "unproved", "unlinked test", "shared test")
KINDS = (*PLANTED, "test deleted", "row deleted")
# Code spans that name no test, and remarks as the real page has them.
REMARKS = ("", " (left only)", ". Real: Ghostty.", ". You: works.", ". Fakes only.", ", `make test`", ". See `~/.claude`, `notes.md`.")
NO_TEST = ("None.", "No workflow.", "`make bench`", "By eye, `full` run. Real: not yet.")
WHATS = ("Open a tab, in the folder you are in now.", "Copy `a \\| b` as one text.", "Press `C-\\` and stay.", "Read the café list.")


class Case:
    def __init__(self, number, rng):
        self.word = "q" + chr(97 + number // 26) + chr(97 + number % 26)
        self.rng, self.planted = rng, set()
        self.tests = {}  # name: file name
        self.rows = []  # id, what, how, spans [(text in code marks, test name)], remark
        self.made = 0
        for _ in range(rng.randint(1, 3)):
            self.row(self.spans([self.test()]))

    def test(self):
        self.made += 1
        name = f"{self.word}{self.made}{self.rng.choice(['', '', 'b'])}"
        self.tests[name] = name + self.rng.choice([".wf", "-keys.wf", "-two-words.wf"])
        return name

    def spans(self, names):
        return [(self.rng.choice([n, TESTS + self.tests[n]]), n) for n in names]

    def row(self, spans, id=None):
        number = max([int(r["id"].split("-")[1]) for r in self.rows], default=0) + 1
        # A test named in How is no proof, so it must not make a link.
        how = self.rng.choice(["`C-a c`", "automatic", f"like `{self.rng.choice([*self.tests])}`"])
        remark = self.rng.choice(REMARKS) if spans else self.rng.choice(NO_TEST)
        row = {"id": id or f"{self.word}-{number}", "what": self.rng.choice(WHATS), "how": how, "spans": spans, "remark": remark}
        self.rows.insert(self.rng.randint(0, len(self.rows)), row)

    def plant(self, kind):
        rng, some = self.rng, self.rng.choice(self.rows)
        if kind == "double id":
            self.row(self.spans([rng.choice([*self.tests])]) if rng.random() < 0.7 else [], id=some["id"])
        elif kind in ("unknown test", "unknown path"):
            self.made += 1
            gone = f"{self.word}{self.made}"
            span = (gone if kind == "unknown test" else f"{TESTS}{gone}-gone.wf", gone)
            if rng.random() < 0.4:
                self.row([span])
            else:
                some["spans"].insert(rng.randint(0, len(some["spans"])), span)
        elif kind == "empty text":
            some["what"] = ""
        elif kind == "unproved":
            self.row([])
        elif kind == "unlinked test":
            self.test()
        elif kind == "shared test":
            self.row(self.spans([rng.choice([*self.tests])]))
        elif kind == "test deleted":
            # The rows still name it, so each of them has a broken link now.
            linked = sorted({n for r in self.rows for _, n in r["spans"]} & self.tests.keys())
            if len(self.tests) < 2 or not linked:
                return
            del self.tests[rng.choice(linked)]
        elif kind == "row deleted":
            if len(self.rows) < 2:
                return
            self.rows.remove(some)
        self.planted.add(kind)


# Two rounds: the same project before and after somebody edits it.
def rounds(seed, count, without=()):
    rng = random.Random(seed)
    first = [Case(n, rng) for n in range(count)]
    for case in first:
        for kind in rng.sample([k for k in PLANTED if k not in without], rng.randint(0, 3)):
            case.plant(kind)
    second = copy.deepcopy(first)
    for case in second:
        case.rng, case.planted = rng, set()
        case.plant(rng.choice(["test deleted", "row deleted", "unproved", "unlinked test"]))
    planted = Counter(kind for case in first + second for kind in case.planted)
    wanted = [k for k in KINDS if k not in without]
    print(f"seed {seed}, {count} cases in 2 rounds, cases with each kind: " + ", ".join(f"{k} {planted[k]}" for k in wanted))
    assert all(planted[k] for k in wanted), "a kind of mistake was never planted"
    return [first, second]


# The files of one round. Each row learns the line it stands on.
def files(cases):
    page, made = "# Generated\n", {}
    for case in cases:
        page += f"\n## {case.word.capitalize()} things\n\n{HEAD}"
        for row in case.rows:
            row["line"] = page.count("\n") + 1
            proof, remark = ", ".join(f"`{text}`" for text, _ in row["spans"]), row["remark"]
            # A row that had no test may get one later. Its remark is a sentence of its own then: a code mark right after another one
            # would make one span of the two, by CommonMark 6.1, and the plan would name a test that the page does not.
            proof += f". {remark}" if proof and remark and remark[0] not in " .," else remark
            page += f"| {row['id']} | {row['what']} | {row['how']} | {proof} |\n"
        made |= {TESTS + file: "ref: own\nexpect a=b\n" for file in case.tests.values()}
    return {"intents.md": page} | made


# What the generator planned, in the words both references and the tool are compared in.
def plan(cases):
    facts = empty_facts()
    for case in cases:
        ids = Counter(r["id"] for r in case.rows)
        facts["double"].update({i: n - 1 for i, n in ids.items() if n > 1})
        for row in case.rows:
            linked = [n for _, n in row["spans"] if n in case.tests]
            for name in linked:
                facts["links"].add((name, row["id"]))
            if len(linked) < len(row["spans"]):
                facts["unknown"][row["line"]] = len(row["spans"]) - len(linked)
            if not linked and ids[row["id"]] == 1:
                facts["unproved"].add(row["id"])
            if not row["what"]:
                facts["empty"].add(row["line"])
        named = {n for r in case.rows for _, n in r["spans"]}
        facts["unlinked"] |= case.tests.keys() - named
    return facts


# double: id to the number of rows after the first. unknown: line to the number of broken links. unproved: ids, without
# the doubled ones. unlinked: tests. links: pairs of test and intent. empty: lines without a text.
def empty_facts():
    return {"double": Counter(), "unknown": Counter(), "unproved": set(), "unlinked": set(), "links": set(), "empty": set()}

# A guide to intent-check

The [README](../README.md) says how to install it and what it costs. This page says what it is, how you work with it, and how far you can trust it. The commands with `claude` in it start an agent, so they count against your plan.

## 1. What it is

intent-check tells you whether a project still does what you wanted, and whether its tests would notice if it stopped. It is two pages of instructions that a coding agent follows: the first makes an agent write down what the project promises, and the second makes a fresh agent compare the project with that page. You correct the page and you decide what to do with the differences, and the agents do the rest.

This is a replay of a real run on the small notes program in [`demo/`](../demo). All four of its tests pass. [The whole report](demo-report.md).

![A small notes program has five promises and four passing tests. After /intent-check, a report lists five problems, each with the side that is wrong and how sure the agent is.](film.gif)

## 2. The idea

**Think of a building inspector.** The builder says that the house is finished, and the builder's own checklist is all ticked. An inspector who did not build it comes with the contract in hand, walks through the rooms, tries the taps, and also looks at whether the ticks on the checklist mean anything. The contract is a page named `INTENT.md`. The inspector is a new agent. The checklist is your tests.

It matters now because agents write both the code and the tests. If the agent misunderstood you, its test misunderstands you in the same way, and everything is green.

```mermaid
flowchart TD
    project["Your project<br/>code, documents, tests"]
    writer["An agent with intent-infer"]
    page["INTENT.md<br/>one page of promises"]
    you(["You"])
    checker["A fresh agent with intent-check"]
    report["INTENT-REPORT.md<br/>at most ten problems on top"]
    project -->|"reads all of it"| writer
    writer -->|"first version"| page
    you -->|"correct it"| page
    page -->|"what should be"| checker
    project -->|"what is"| checker
    checker --> report
    report -->|"you decide which side is wrong"| you
```

**What it is made of.** Text. The two instructions have about 100 lines together, in plain English in Markdown files. There is no program of ours: nothing is compiled, and nothing runs in the background. Borrowed is everything else: Claude Code runs the agent, the model does the reading and judging, and git keeps the page and its history.

The decisions behind this, each with its reason, are in [adrs/skills.md](../adrs/skills.md).

## 3. The interface

**What kind of thing is it?** Two commands that you type to an agent, and two Markdown files. There is no SDK, no library to import, and no settings file.

| You type | What happens | What you have afterwards |
|---|---|---|
| `/intent-infer` | an agent reads the project and writes the page. If there is a page, it leaves it alone and tells you what it would add | `INTENT.md` |
| `/intent-check` | a fresh agent compares the whole project with the page | `INTENT-REPORT.md` |
| `/intent-check 3 8` | the same for promises 3 and 8 only | `INTENT-REPORT-PART.md` |
| `/intent-check break 4` | it also breaks promise 4 in a copy, in two ways, and sees whether a test notices | `INTENT-REPORT-PART.md`, with a table of the breaks |

**What runs this?** Claude Code. When you type `/intent-check`, it takes our page of instructions and gives it to an agent as its task. A page of instructions with a name is called a **skill**. It works like a recipe that you hand to a cook who can already cook.

**Where does the command come from?** From the folder with the skill. It has to be loaded, either for one session with `--plugin-dir` and a path, or for good by installing it. Part 4 shows the first way.

**Does my code go anywhere?** To the model, as in every session of Claude Code, and nowhere else. The skills themselves have no server and send nothing.

**Why is it not quite the same in Codex and Copilot?** The pages are the same, since all three read the same format. But only Claude Code has a switch that starts a fresh agent by itself. In the other two you have to open a new session for the check, or the builder judges its own work. The skill says so to the agent, but it cannot force it. We only tried the installation there, and nobody has run the skills in them.

### The whole of a small example

This is a complete page. It belongs to a notes program of 67 lines, named jot, in [`demo/`](../demo):

```markdown
# What jot promises

1. A note that was added is there after a restart.
2. `list` shows the newest note first.
3. `delete` asks before it deletes, unless `--yes` is given.
4. `export` writes all notes as valid JSON.
5. A command that fails leaves the notes as they were.
```

- **The heading** is free. The agent looks for a page that lists what the project is meant to do, also under another name, such as a features page.
- **The numbers** are how you speak about a promise. `/intent-check 3` means the third line. They are not fixed ids: if you put a new promise in the middle, the others move.
- **Promise 1** says what a user gets, and not how. "Saves to a file" would be about the inside, and it could be true while your notes are gone.
- **Promise 3** has its exception in the same sentence. A promise without its exceptions gives you false alarms.
- **Promise 5** is of the most useful kind. It says what must never happen, and tests rarely cover that.

There is no syntax to learn and nothing that can be formally wrong. An unclear sentence is the only mistake you can make, and the report then says "not decided". A page that an agent writes also has the file and line behind each promise, a list of places where documents, tests and code disagree, and questions for you.

**And this is what comes back,** one problem out of a real report on jot:

```markdown
2. **`delete` deletes at once and never asks.**
   - Against entry 3 (`INTENT.md:5`). `jot.py:52-54` calls `delete` directly and nothing reads `--yes` [...]
   - **Wrong side:** `code`, and the test `test_delete` (`test_jot.py:25-28`), which demands that
     `delete 1` without `--yes` deletes without a question.
   - **How sure:** `seen`
```

- **The bold line** is the problem as a user meets it. You can stop reading there.
- **"Against entry 3"** names the promise. "Entry" is the agent's word for a promise. The names with numbers are files and lines, for the agent that mends it.
- **Wrong side** is one of five: the code, the page, a document, a test, or "not decided" when only you can say. Here two are wrong. The test wants the wrong behaviour, so it would turn red if somebody mended the program. This is the finding that no count of tests gives you.
- **How sure** is "seen" when the agent ran it and saw it happen, and "read" when it follows from the code alone.

The rest of a report is one line for each smaller thing, and a table: for each promise, whether it holds and whether a test would notice if it broke.

**Can I say what is important, or which kinds of problems I want?** Not in a setting. You can write it behind the command in plain words, since the agent reads what stands there. We have not tried how well that works.

## 4. What building with it looks like

### See it once (1 to 2 minutes, about $0.30 at list price)

From the root of a clone:

```sh
cd demo
claude -p "/intent-check" --plugin-dir ../plugins/intent-check --permission-mode auto
cat INTENT-REPORT.md
```

`-p` prints one answer at the end and nothing before. `--plugin-dir` loads the skills for this run only. `--permission-mode auto` lets the agent run commands without asking each time.

### On a project that exists

1. **Load the skills.** Go to the project and start Claude Code with `claude --plugin-dir` and the path of `plugins/intent-check` in your clone. Or install the plugin once, as the [README](../README.md#install) says.
2. **Type `/intent-infer`.** On two real projects it took 3 to 15 minutes. You get 15 to 25 promises.
3. **Correct the page.** This is your work, and nobody can do it for you. Look for promises that are only true by accident, for ones that are missing, and answer the questions at the end. Then commit it.
4. **Type `/intent-check`.** It took 5 to 39 minutes on the same two projects. The long times are for a program that has to be built first.
5. **Go through the problems from the top** and say for each which side gives way.

### From an empty folder

The page can also come first. We have not run this way from start to end, so it is a proposal: write five promises before there is any code, let an agent build what they say, and let a fresh one check it. The page is then the order, and the check is the acceptance.

### How agents work with it

```mermaid
sequenceDiagram
    actor You
    participant Builder as Agent that builds
    participant Checker as Fresh agent
    participant Copy as Copy of the project
    You->>Builder: build or change something
    Builder->>Builder: writes code and its tests, all green
    You->>Checker: /intent-check
    Checker->>Checker: reads the page, the code and the tests
    Checker->>Copy: runs the program and the tests
    Copy-->>Checker: what really happened
    Checker-->>You: a report in Markdown
    You->>Builder: which problems to mend, and on which side
    Builder->>Builder: mends them
    You->>Checker: /intent-check again
```

**What the building agent gets** is text: the problem as a user meets it, the file and line on both sides, and which test wants the wrong thing. It can start from that without searching.

**What stops a wrong result?** Honestly, only you and the second check. Nothing blocks a merge. The checking agent works in a copy, so it cannot spoil the project, and it may not touch the page or the tests, so it cannot make itself right.

## 5. How its work is verified

There are two questions here: can you trust one report, and how do we know that the two pages of instructions are any good?

```mermaid
flowchart TD
    finding["A finding of the agent"]
    refute["It tries to prove itself wrong"]
    ran{"Could it run it?"}
    seen["seen"]
    readonly["read"]
    breaks["break: the program is broken in a copy<br/>and the tests have to notice"]
    you(["You decide"])
    bench["Our bench: projects with faults that we know"]
    skill["The two pages of instructions"]
    finding --> refute --> ran
    ran -->|"yes"| seen --> you
    ran -->|"no"| readonly --> you
    readonly -->|"when it matters"| breaks --> you
    bench -->|"tried by hand after a change"| skill
    skill --> finding
```

| Check | What it catches | What it cannot catch |
|---|---|---|
| The agent runs the program in a copy | promises that are broken right now | what needs a real account, a second computer, or weeks of use |
| The agent reads what each test compares | tests that compare nothing, and tests that want the wrong thing | a test that fails to run what it claims to, in a way that does not show in its text |
| `break`: two breaks for each promise | a test that sleeps, with proof | breaks that the agent did not think of |
| Our bench of planted faults | instructions that got worse | faults of a kind that we did not plant |

**What is strong.** The verdicts on tests were compared with something that is not an opinion. One agent broke 14 promises in two ways each, without knowing what two others had said about the tests. Where both had said "the tests would notice", the tests noticed all 14 breaks. Where both had said "they would not", they noticed none of 2. We tried 13 reported problems on two projects, by hand or with a script, and all were real.

**What is thin.**

- **There is no automatic test of the skills.** `make test` and `make check` only look at whether the files have the right form and whether the demo still has its faults. Whether the instructions still work is tried by hand, by an agent, and only when somebody remembers.
- **The bench is small, and we made it ourselves.** Ten faults in one project, planted by the same hand that wrote the instructions. All good candidates found all ten, so the bench can say that something is broken and not that something got better.
- **The demo is hardcoded in the same way.** It has three known faults, and we have seen eight runs find them. That shows that the thing works at all, and little more.
- **One model from one company.** The agent that checks and the agent that builds have learned from the same texts, so they may be blind in the same place. Nobody has measured that.
- **We do not know what it misses.** One run on a command-line tool overlooked a real fault, and we only know because another tool had found it.

**What a better way would be.** Take faults that really happened. Every project has commits that mend something. Go to the state before such a commit, let the check run, and see whether it finds what was mended later. Nobody has to invent a fault, the answer is known, and it can be repeated with every change of the instructions. That is not built.

## 6. Limits

- **It does not find everything.** The big things come up in every run that we compared, and the small ones in some. If you need more, run it twice; what only one run found is often still true. Never read an empty report as proof.
- **It can call something a problem that you wanted.** You see this as "not decided", or as "wrong side: code" where you had changed your mind. It costs you a minute, and the remedy is a better sentence on the page.
- **The page gets old.** Nothing reminds you when you change your mind and forget the page. You notice at the next check, when it calls the new behaviour wrong.
- **It takes minutes, and it counts against your plan.** A project of 2,000 lines took 5 minutes, and one of 5,000 lines between 7 and 39. At list price a check cost $1.80 to $5.70. That is fine once a week or before a release, and too slow for each save of a file.
- **The instruction is no fence.** The agent is told to work in a copy and to leave real accounts alone. In our trials it read a harmful test command and did not run it. But nothing would stop it by force. On code that you would not run yourself, do not use it.
- **What needs a person is only read.** A screen that has to look right, a sound, a click in another program: the agent reads the code and says "read". On one of our test projects this was the whole full-screen part.
- **Large projects are untried.** 5,000 lines is the largest so far. We expect that it gets shallow somewhere above that, since one agent reads everything. Until then, name a folder behind the command.

## 7. Where to read more

- [The instructions that check](../plugins/intent-check/skills/intent-check/SKILL.md), [those that write the page](../plugins/intent-check/skills/intent-infer/SKILL.md), and [those for break](../plugins/intent-check/skills/intent-check/references/break.md). This is the whole product, and it takes five minutes to read.
- [evidence.md](evidence.md): every trial with its numbers, times and prices.
- [example/INTENT.md](../example/INTENT.md) and [example/INTENT-REPORT.md](../example/INTENT-REPORT.md): a page and a report for a real project, as the agent wrote them.

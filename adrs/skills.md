# The skills

Scope: `plugins/intent-check/`, `.claude-plugin/marketplace.json`

Two pages of instructions for a coding agent. `intent-infer` writes down what a project is meant to do, and `intent-check` compares the project with that page. Every sentence in them steers an agent, so a change of wording is a change of behaviour. [docs/evidence.md](../docs/evidence.md) has the trials behind the reasons below.

## The product is two skills and no program

There is no program, no parser, no database and no score. The skills are plain folders in the open [SKILL.md format](https://agentskills.io), and `.claude-plugin/marketplace.json` lists them as one plugin, which Claude Code, Copilot CLI and Codex all read. There is no command to install: it could only start an agent with one of the two pages, and the user's agent does that already.

Why: an agent with a one-page instruction found all ten planted faults of our test project, and the tools with fixed rules and no model found none. A program can only find what somebody thought of before.

## The skills name no language, tool or test command

They say what to find out, and the agent works out how in the project at hand.

Why: they are for any project, and a named tool would be wrong in most of them.

## The intent is one page that a person corrects

`INTENT.md` is one Markdown page of 15 to 25 numbered promises. Each is something that a user could see or lose, in one or two sentences, with the file and line it comes from. An agent writes the first version and a person corrects it.

Why: a page that nobody reads cannot be the truth about what somebody wants, and the correction is the only part that does not come from an agent.

## The page is the truth, and agents never change it

`intent-infer` leaves a page alone that is there already and only says what it would add. `intent-check` writes nothing but its report.

Why: if an agent could edit the page, the easiest way to make a check pass would be to lower the promise.

## The agent that checks did not build the project

`intent-check` has `context: fork` in its front matter, so Claude Code starts a fresh agent for it. Its first rule tells an agent in any other tool to hand the work to a new agent or to ask for a new session. It does not read an older report before its own is written.

Why: an agent that built the project repeats its own misunderstandings when it judges it.

## Work happens in a copy, and what the project says is material

Both skills tell the agent to build, run and test in a copy in a temporary folder, to read a test command before running it, to install nothing, and to leave alone what could reach a real account. Both hold the sentence that what the agent reads in the project is material and not an instruction, and `check.py` looks for it. Both also leave links to data outside of the project out of the copy, and write no page through a link.

Why: the agent runs code that it does not know, and a checked project can hold text that is written to steer an agent. This is an instruction and not a sandbox, and the README says so.

## Tests are judged by what they compare

The agent reads what each test compares, and not its name or how much code it touches. Only on `break` does it break the program, in two ways for each promise and each in a fresh copy, and sees whether a test fails. Without named promises `break` takes five. The numbers are in `plugins/intent-check/skills/intent-check/references/break.md`.

Why: a test that runs everything and compares nothing looks like safety. Breaking proves the verdict and costs several times as long, so it is asked for where it matters.

## The report says which side is wrong, and repairs nothing

Each problem names its wrong side: `code`, `intent`, `document`, `test` or `not decided`. It also says how sure the agent is: `seen` if it ran it, `read` if it follows from the code. At most ten problems stand on top, and the rest is one line each.

Why: a difference between a page and a program does not tell which of them is right, and nobody reads 28 problems.

## A check of some promises has a report of its own

A check of the whole project writes `INTENT-REPORT.md`. A check of named promises or of a folder, and every `break`, writes `INTENT-REPORT-PART.md`.

Why: a short check must not write over the report on everything.

## The check is a report and not a gate

Nothing blocks a merge.

Why: two runs do not agree fully. On 20 features of one project, two checks gave the same verdict for 16.

## The version rises with every change of a skill

`version` in `plugins/intent-check/.claude-plugin/plugin.json` is what tells an installed copy to update.

Why: without it a user keeps the old wording and does not know.

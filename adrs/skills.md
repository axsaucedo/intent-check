# Design

Three decisions, as they stand today.

## Two skills and no program

The product is two pages of instructions for an agent: `intent-infer` writes down what a project is meant to do, and `intent-check` compares the project with it. There is no program, no parser, no database and no score. An agent with a one-page instruction did this work as well as every tool we tried, and the tools with fixed rules and no model found none of our ten planted faults ([evidence](evidence.md)).

The skills are plain folders in the open [SKILL.md format](https://agentskills.io), so many agents can use them. `.claude-plugin/marketplace.json` lists them as one plugin, and Claude Code, Copilot CLI and Codex all read that file. There is no command to install: it could only start an agent with one of the two pages, and your agent does that already.

## One page that a person corrects

The intent is one Markdown page of 15 to 25 promises, each with its source. An agent writes the first version, you correct it, and from then on it is the truth. Agents may propose changes to it and never make them. So `intent-infer` leaves a page alone that is there already, and `intent-check` writes nothing but its report.

A model in many files or a formal specification finds a little more. We think that nobody would read or correct it.

## A fresh agent checks, and a person decides

The agent that checks did not build the project and does not see the conversation that did. It judges tests by reading what they compare, and breaks the program in a copy only when you ask for it.

The report has at most ten problems on top. Each says which side seems wrong, since a difference between a page and a program does not tell you which of them is right. What happens with a problem is your decision. The check is not a gate, because two runs do not agree fully.

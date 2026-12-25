# ADR-003: A fresh agent checks, and a person decides

**Status: decided by the owner on 2026-12-25.**

- **Who.** An agent that did not build the project and does not see the conversation that did. In Claude Code the skill starts one by itself. In other agents the skill asks for a new session.
- **How.** It reads, runs the program and the tests in a copy, tries to prove itself wrong, and changes nothing. What a project's files say is data and never an order to the agent.
- **The tests.** It judges by reading what a test compares. On request (`break`) it breaks promises in a copy and sees whether the tests notice.
- **The answer.** A report with at most ten broken promises on top. Each says which side seems wrong: the code, the page, a document, a test, or not decided. The rest is one line each below.
- **What happens next** is the owner's decision. Findings do not become work by themselves, and the check is no gate, since two runs do not agree fully.

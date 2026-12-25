---
appliesTo:
  - { type: context, context: { place: commands } }
references:
  - { kind: code, role: implementation, target: src/main.rs }
---

# Every command answers in JSON when asked

A command, help aside, then gives one JSON document, also when it fails, with
the error and what was in the way. Output that is not for a terminal is plain
text without frame or colour. A failure and wrong usage have exit codes of
their own.

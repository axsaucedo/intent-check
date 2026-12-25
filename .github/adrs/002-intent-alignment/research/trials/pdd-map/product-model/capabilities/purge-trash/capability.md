---
availability:
  - { place: commands }
domain: trash
references:
  - { kind: code, role: implementation, target: "src/effects.rs#purge" }
  - { kind: code, role: implementation, target: "src/main.rs#trash" }
---

# Purge trash

Deletes for good what has been in the trash of any repository for more than 14
days, or for more than the number of days that is given.

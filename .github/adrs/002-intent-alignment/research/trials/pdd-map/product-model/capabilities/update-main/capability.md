---
availability:
  - { place: commands }
  - { place: screen }
references:
  - { kind: code, role: implementation, target: "src/mainline.rs#update" }
  - { kind: code, role: implementation, target: "src/screen.rs#updated" }
---

# Update main

Fetches origin and moves the local main forward to it, in every repository,
together with the checkout that main is in. The commands can do it for one
repository alone.

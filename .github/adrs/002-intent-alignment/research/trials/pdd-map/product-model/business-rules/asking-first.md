---
appliesTo:
  - { type: context, context: { place: screen } }
references:
  - { kind: code, role: implementation, target: "src/screen.rs#panel_key" }
---

# The screen changes nothing without a yes

Before it creates, lands, removes, restores, cleans up or updates, the screen
says what will happen and what is known to be in the way. Any answer but yes
leaves everything as it is.

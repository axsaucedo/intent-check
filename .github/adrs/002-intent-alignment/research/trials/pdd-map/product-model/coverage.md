---
scope: The whole wtt program.
method: Static reading of all source files; the checks were read as leads by their descriptions.
covered:
  - description: The program's source code.
    paths: [src/]
exclusions:
  - description: Third-party crates kept beside the source.
    paths: [vendor/]
  - description: The automated checks and their picture tool.
    paths: [check/]
  - description: Build, formatting and task files.
    paths: [Cargo.toml, Cargo.lock, Makefile, rustfmt.toml, .cargo/]
unmapped: []
limitations: []
---

# Coverage

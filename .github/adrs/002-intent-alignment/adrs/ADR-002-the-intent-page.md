# ADR-002: One page that a person corrects

**Status: decided by the owner on 2026-12-25.**

The intent of a project is one Markdown page, `INTENT.md`: 15 to 25 numbered sentences on what a user can rely on, the most important first, each with its source. After them come the places where documents, tests and code disagree, and the questions that only the owner can answer.

An agent writes the first version. The owner corrects it, and from then on it is the truth. **Agents may propose changes to it and never make them.** So `intent-infer` does not overwrite a page that exists, and `intent-check` changes nothing but its own report.

A page of another name that does the same job is used as it is.

A model in many files and a formal specification find a little more. Nobody would read or correct them.

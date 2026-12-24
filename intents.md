# Intents

What `intents` is supposed to do. The tool checks this page itself: `make run ARGS=check`. The README has the commands.

## The page

| Id | What you can do, and why | How | Proof |
|---|---|---|---|
| page-1 | Add an intent with an id, the why, how it is used and its proof, in a file a person can read. | `intents add` | `c09` |
| page-2 | Get every mistake in the page with its line, so that a broken link is found before somebody trusts it. | `intents check` | `c01`, `c02`, `c06`, `c07` |
| page-3 | Load a page that has no ids, such as phactory's, and print it again without losing anything. | `intents load`, `intents print --plain` | `c03`, `c10` |
| page-4 | Get every answer as JSON, for an agent or a loop. | `--json` | `c05`, `c11` |

## Links

| Id | What you can do, and why | How | Proof |
|---|---|---|---|
| links-1 | List the intents nothing proves, to know what is only hoped for. | `intents list --unproved` | `c01`, `c02`, `c03` |
| links-2 | List the intents proved only by answers the building agent wrote, since those show that it agrees with itself. | `intents`, `intents list --own` | `c04`, `c08` |
| links-3 | List the tests that prove no intent. | `intents tests --unlinked` | `c01`, `c02`, `c03` |
| links-4 | Ask which intents a test belongs to. | `intents tests NAME` | `c01` |
| links-5 | Ask which intents a commit belongs to, and see the ones that belong to none. | `intents commits` | `c12` |
| links-6 | Ask which intent a finding belongs to and get candidates, or an honest none. | `intents finding` | `c15` |

## Time

| Id | What you can do, and why | How | Proof |
|---|---|---|---|
| time-1 | See the intents whose text changed after somebody last looked at their proof. | `intents list --changed`, `intents looked` | `c13`, `c16` |
| time-2 | Run the proof of an intent and keep when it last passed. | `intents prove` | `c14` |

## The look

| Id | What you can do, and why | How | Proof |
|---|---|---|---|
| look-1 | Read every answer on a terminal in the purple neon look of phactory, and get it plain in a pipe. | any command | `c17`, `c18`, `c19`, `c20` |

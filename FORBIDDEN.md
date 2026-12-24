# Forbidden dependencies

What this project may not borrow, so the run cannot import the hard part instead of building it. `make lint` enforces it.

The hard part is reading intents, checking their links and saying who wrote each expected answer. These do some of that, so the tool may not import them, call them or copy from them:

- openfasttrace
- doorstop
- lobster
- sphinx-needs
- strictdoc

Checks under `tests/` may run OpenFastTrace and Doorstop as separate programs to compare answers. OpenFastTrace is GPL and LOBSTER is AGPL, so nothing is copied from either.

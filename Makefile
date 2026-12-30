.DEFAULT_GOAL := help
.PHONY: help setup run test check test-all lint film clean install start serve tests

install: setup
start serve: run
tests: test

help: ## list the targets
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

setup: ## look for the tools that the other targets need. Nothing is installed
	@for t in python3 git; do command -v $$t || { echo "missing: $$t"; exit 1; }; done
	@command -v claude || echo "claude is missing: make run and make check need Claude Code"

run: ## check the demo with Claude Code. It starts an agent: a minute, and about 0.30 dollars at list price
	cd $(CURDIR)/demo && claude --plugin-dir ../plugins/intent-check "/intent-check"

test: ## the plugin files, the links and the demo, without an agent
	@python3 $(CURDIR)/check.py

check: ## let Claude Code validate the plugin and the marketplace file. No agent starts
	claude plugin validate $(CURDIR)
	claude plugin validate $(CURDIR)/plugins/intent-check

# test-all is make test and make check, to the end whatever one of them says. It takes seconds, so nothing runs side by side. Not in it:
# - make run, which starts an agent and costs. docs/evidence.md has the trials with one
# - example/try.py, which tries the problems of a report on a library that is not here, and judges nothing
# - make film, which draws
test-all: ## every check that needs no agent, and how many passed. Needs Claude Code
	@for t in git claude; do command -v $$t > /dev/null || { echo "make test-all needs $$t, which is not on this machine"; exit 1; }; done
	@mkdir -p $(CURDIR)/tmp
	@python3 $(CURDIR)/check.py > $(CURDIR)/tmp/test-all.txt 2>&1; code=$$?; cat $(CURDIR)/tmp/test-all.txt; \
	  ok=$$(grep -c '^ok  ' $(CURDIR)/tmp/test-all.txt); red=$$(grep -c '^FAIL  ' $(CURDIR)/tmp/test-all.txt); end=; \
	  tail -1 $(CURDIR)/tmp/test-all.txt | grep -qE '^(all passed|[0-9]+ failed)$$' || end=", and check.py did not come to its end"; \
	  for f in $(CURDIR) $(CURDIR)/plugins/intent-check; do if claude plugin validate $$f; then ok=$$((ok + 1)); else red=$$((red + 1)); fi; done; \
	  echo "test-all: $$ok of $$((ok + red)) checks passed, $$red failed$$end"; [ $$code = 0 ] && [ $$red = 0 ] && [ -z "$$end" ]

# demo/ is broken on purpose, so there ruff looks only for what cannot run (F and E9). Elsewhere it also looks for likely mistakes (B).
lint: ## ruff, on every Python file
	@command -v ruff > /dev/null || { echo "missing: ruff, which reads the Python"; exit 1; }
	@cd $(CURDIR) && ruff check --quiet --isolated --no-cache --select F,E9,B check.py docs example
	@cd $(CURDIR) && ruff check --quiet --isolated --no-cache --select F,E9 demo

film: ## draw docs/demo.svg again, from the real demo
	@python3 $(CURDIR)/docs/film.py

clean: ## remove what a run of the demo leaves behind
	@rm -rf $(CURDIR)/demo/__pycache__ $(CURDIR)/demo/jot.json $(CURDIR)/demo/INTENT-REPORT.md $(CURDIR)/demo/INTENT-REPORT-PART.md

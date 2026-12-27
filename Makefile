.DEFAULT_GOAL := help
.PHONY: help setup run test check film clean install start serve tests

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

film: ## draw docs/demo.svg again, from the real demo
	@python3 $(CURDIR)/docs/film.py

clean: ## remove what a run of the demo leaves behind
	@rm -rf $(CURDIR)/demo/__pycache__ $(CURDIR)/demo/jot.json $(CURDIR)/demo/INTENT-REPORT.md $(CURDIR)/demo/INTENT-REPORT-PART.md

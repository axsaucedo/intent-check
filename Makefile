.DEFAULT_GOAL := help
.PHONY: help check

help: ## list the targets
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

check: ## validate the plugin and the marketplace file
	claude plugin validate .
	claude plugin validate plugins/intent-check

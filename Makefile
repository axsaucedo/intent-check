.DEFAULT_GOAL := help
.PHONY: help setup run test look lint count clean

JAR := tmp/refs/openfasttrace-4.12.1.jar
JAR_URL := https://github.com/itsallcode/openfasttrace/releases/download/4.12.1/openfasttrace-4.12.1.jar
JAR_SHA := c2fada67389e8af202d60c78bf007c8134d3b96a735705d05f52b56993eec529

help: ## list the targets
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

setup: $(JAR) ## install the tool and the two references for the checks
	uv sync --quiet

$(JAR):
	mkdir -p $(@D)
	curl -sfL -o $@.part $(JAR_URL)
	echo "$(JAR_SHA)  $@.part" | shasum -a 256 -c -
	mv $@.part $@

run: ## run the tool on this project's own page, ARGS="list --own" for a command
	uv run --quiet intents $(ARGS)

test: setup ## run every check, or one with NAME=c01
	uv run --quiet python tests/run.py $(NAME)

look: setup ## show every screen of the tool on a small made-up project
	uv run --quiet python tools/look.py

lint: ## look for mistakes in the code and for forbidden dependencies
	uv run --quiet ruff check .
	uv run --quiet python tools/forbidden.py

count: ## count the changes to the product, its checks and the records
	uv run --quiet python tools/count.py

clean: ## remove what the checks leave behind, but not the references
	find tmp -mindepth 1 -maxdepth 1 ! -name refs -exec rm -rf {} +

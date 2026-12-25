TF       := terraform -chdir=terraform
VAR_FILE := -var-file=environments/localstack.tfvars
PYTHON   := .venv/bin/python

.DEFAULT_GOAL := help
.PHONY: help up init plan apply test test-integration lint destroy down

help: ## Show the available commands
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "%-18s %s\n", $$1, $$2}'

up: ## Start LocalStack and wait until it is ready
	docker compose up -d --wait

init: ## Download the Terraform providers
	$(TF) init -input=false

plan: init ## Show what Terraform would change
	$(TF) plan $(VAR_FILE)

apply: init ## Deploy the stack to LocalStack
	$(TF) apply -auto-approve $(VAR_FILE)

.venv/.installed: requirements-dev.txt
	python3 -m venv .venv
	$(PYTHON) -m pip install --quiet -r requirements-dev.txt
	touch $@

test: .venv/.installed ## Run the unit tests (LocalStack not needed)
	$(PYTHON) -m pytest

test-integration: .venv/.installed ## Test the deployed API (after make up and make apply)
	$(PYTHON) -m pytest tests/integration

lint: .venv/.installed init ## Run the same checks as the pipeline (needs tflint and checkov)
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .
	terraform fmt -check -recursive
	$(TF) validate
	tflint --init
	tflint --recursive --config "$(CURDIR)/.tflint.hcl"
	checkov --config-file .checkov.yaml

destroy: init ## Delete the stack from LocalStack
	$(TF) destroy -auto-approve $(VAR_FILE)

down: ## Stop LocalStack and delete its data
	docker compose down --volumes

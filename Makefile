# =============================================================================
# DeepVision – Makefile
# =============================================================================
# Convenience targets for local development and CI.
# Usage:  make <target>
# =============================================================================

IMAGE   := deepvision
TAG     := latest
COMPOSE := docker compose

.PHONY: help build run test lint shell clean prune logs

## help: Show this help message
help:
	@echo ""
	@echo "  DeepVision – available make targets"
	@echo "  ------------------------------------"
	@grep -E '^##' Makefile | sed 's/## /  /'
	@echo ""

# ---------------------------------------------------------------------------
# Docker
# ---------------------------------------------------------------------------

## build: Build the Docker image
build:
	$(COMPOSE) build

## run: Run the application (requires X11/display on host)
run:
	xhost +local:docker
	$(COMPOSE) up app

## test: Run the test suite inside Docker
test:
	$(COMPOSE) --profile ci run --rm test

## shell: Open an interactive shell inside the app container
shell:
	$(COMPOSE) run --rm --entrypoint /bin/bash app

## logs: Follow logs from the running app container
logs:
	$(COMPOSE) logs -f app

## clean: Stop and remove containers and orphan networks
clean:
	$(COMPOSE) down --remove-orphans

## prune: Remove stopped containers, dangling images and build cache
prune:
	docker system prune -f

# ---------------------------------------------------------------------------
# Local development (no Docker)
# ---------------------------------------------------------------------------

## install: Install Python dependencies locally
install:
	pip install --upgrade pip
	pip install -r requirements.txt

## install-dev: Install dev/test dependencies locally
install-dev: install
	pip install flake8 mypy pytest pytest-cov

## lint: Run linters locally
lint:
	flake8 biovision/ main.py --max-line-length=100 --ignore=E501,W503
	mypy biovision/ main.py --ignore-missing-imports

## test-local: Run tests locally (no Docker)
test-local:
	python -m pytest tests/ --tb=short --cov=biovision --cov-report=term-missing -q

## run-local: Run the application locally
run-local:
	python main.py

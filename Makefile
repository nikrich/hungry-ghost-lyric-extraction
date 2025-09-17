SHELL := /bin/bash
PYTHON ?= python3.11
VENV := .venv
PIP := $(VENV)/bin/pip
PY := $(VENV)/bin/python

.PHONY: help venv install install-optional install-dev format lint test run clean

help:
	@echo "Targets:"
	@echo "  venv              Create virtualenv"
	@echo "  install           Install runtime deps and package"
	@echo "  install-optional  Install demucs/torch (optional)"
	@echo "  install-dev       Install dev tools (ruff, black, pytest)"
	@echo "  format            Run black and ruff --fix"
	@echo "  lint              Run ruff and black --check"
	@echo "  test              Run unit tests"
	@echo "  run               Show CLI help"
	@echo "  clean             Remove caches and build artifacts"

venv:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip

install: venv
	$(PIP) install -r requirements.txt
	$(PIP) install -e .

install-optional:
	$(PIP) install -r requirements-optional.txt || true

install-dev:
	$(PIP) install -r requirements-dev.txt

format:
	$(VENV)/bin/black src tests
	$(VENV)/bin/ruff check src tests --fix

lint:
	$(VENV)/bin/ruff check src tests
	$(VENV)/bin/black --check src tests

test:
	PYTHONPATH=src $(VENV)/bin/pytest

run:
	$(VENV)/bin/lyrics-extract --help

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage build dist
	find . -name "__pycache__" -type d -exec rm -rf {} +

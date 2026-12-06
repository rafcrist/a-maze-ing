PYTHON ?= python3
CONFIG ?= config.txt
MAIN := a_maze_ing.py
FLAKE8_EXCLUDE := .venv,venv,build,dist,.git,__pycache__,.mypy_cache,.pytest_cache
MYPY_FLAGS := --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

.PHONY: install run debug clean lint lint-strict

install:
	$(PYTHON) -m pip install flake8 mypy build

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	find . -type d \( -name .venv -o -name venv -o -name .git \) -prune -o -type d \( -name __pycache__ -o -name .mypy_cache -o -name .pytest_cache \) -prune -exec rm -rf {} +
	rm -rf build dist *.egg-info

lint:
	$(PYTHON) -m flake8 --exclude=$(FLAKE8_EXCLUDE) .
	$(PYTHON) -m mypy . $(MYPY_FLAGS)

lint-strict:
	$(PYTHON) -m flake8 --exclude=$(FLAKE8_EXCLUDE) .
	$(PYTHON) -m mypy . --strict

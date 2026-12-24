# Contributing

Thanks for your interest in PyInchant.

## Development setup

- Python 3.11 or newer
- Git
- A virtual environment is recommended

Install the project and development tools with:

    python -m venv .venv
    python -m pip install -e ".[dev]"

Run the test suite:

    python -m pytest

Check lint:

    ruff check .

## Project standards

- Keep APIs simple and Python-like.
- Prefer complete, tested implementations over placeholder features.
- Do not claim a capability is available until it works and has tests.
- Preserve cross-platform behavior.
- Keep changes focused and document architectural decisions.

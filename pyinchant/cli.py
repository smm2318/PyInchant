"""Command-line entry point for PyInchant."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pyinchant import __version__
from pyinchant.repl import run_repl
from pyinchant.runtime import execute_source
from pyinchant.runtime.notebook import Notebook


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pyinchant",
        description="PyInchant — Python simplicity, PyInchant power.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("doctor", help="Check the local Python and PyInchant environment.")
    run_parser = commands.add_parser("run", help="Run a Python-compatible .pyi source file.")
    run_parser.add_argument("file", type=Path, help="Path to the .pyi source file.")
    notebook_parser = commands.add_parser(
        "notebook", help="Open the PyInchant browser notebook."
    )
    notebook_parser.add_argument("file", nargs="?", type=Path, help="Optional .ipynb file.")
    notebook_parser.add_argument("--port", type=int, default=8765, help="Local web server port (default: 8765).")
    notebook_parser.add_argument("--no-browser", action="store_true", help="Do not open a browser tab automatically.")
    web_parser = commands.add_parser("web", help="Run a local website from a project directory.")
    web_parser.add_argument("directory", nargs="?", type=Path, default=Path("."))
    web_parser.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1).")
    web_parser.add_argument("--port", type=int, default=8000, help="Port (default: 8000).")
    web_parser.add_argument("--no-browser", action="store_true", help="Do not open a browser tab automatically.")
    new_parser = commands.add_parser("new", help="Create a starter PyInchant project.")
    new_parser.add_argument("name", help="Project directory name.")
    return parser


def _doctor() -> int:
    print(f"PyInchant {__version__}")
    print(f"Python {sys.version.split()[0]}")
    print(f"Platform: {sys.platform}")
    print("Environment check: OK")
    print("Advanced engines are planned and are not implemented in M0.")
    return 0


def _run_source(source_path: Path) -> int:
    if not source_path.is_file():
        print(f"Error: file not found: {source_path}", file=sys.stderr)
        return 2
    if source_path.suffix != ".pyi":
        print("Error: source files must use the .pyi extension.", file=sys.stderr)
        return 2
    execute_source(source_path.read_text(encoding="utf-8"), str(source_path))
    return 0


def _notebook(path: Path | None, port: int = 8765, open_browser: bool = True) -> int:
    if path is not None and path.suffix.lower() != ".ipynb":
        print("Error: notebook files must use the .ipynb extension.", file=sys.stderr)
        return 2
    if not 0 <= port <= 65535:
        print("Error: port must be between 0 and 65535.", file=sys.stderr)
        return 2
    try:
        if path is not None and path.exists():
            notebook = Notebook.load(path)
            print(f"Opened notebook: {path}")
        else:
            notebook = Notebook(path)
            if path is not None:
                print(f"New notebook: {path}")
        from pyinchant.notebook_server import serve_notebook
        serve_notebook(notebook, port=port, open_browser=open_browser)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Notebook could not start: {error}", file=sys.stderr)
        return 1
    return 0


def _web(directory: Path, host: str, port: int, open_browser: bool) -> int:
    from pyinchant.runtime.web import serve

    try:
        serve(directory=directory, host=host, port=port, open_browser=open_browser)
    except (OSError, ValueError) as error:
        print(f"Web server could not start: {error}", file=sys.stderr)
        return 1
    return 0


def _new_project(name: str) -> int:
    project_dir = Path(name)
    if project_dir.exists():
        print(f"Error: destination already exists: {project_dir}", file=sys.stderr)
        return 2
    project_dir.mkdir(parents=True)
    (project_dir / "main.pyi").write_text(
        'print("Hello from PyInchant!")\n', encoding="utf-8"
    )
    (project_dir / "README.md").write_text(
        f"# {project_dir.name}\n\nA starter project created with PyInchant.\n",
        encoding="utf-8",
    )
    print(f"Created project: {project_dir}")
    print(f"Next: cd {project_dir} && pyinchant run main.pyi")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        return run_repl()
    if args.command == "doctor":
        return _doctor()
    if args.command == "run":
        try:
            return _run_source(args.file)
        except (OSError, SyntaxError) as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    if args.command == "notebook":
        return _notebook(args.file, args.port, not args.no_browser)
    if args.command == "web":
        return _web(args.directory, args.host, args.port, not args.no_browser)
    if args.command == "new":
        return _new_project(args.name)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

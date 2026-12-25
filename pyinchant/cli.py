"""Command-line entry point for PyInchant."""

from __future__ import annotations

import argparse
import codeop
import json
import sys
from pathlib import Path

from pyinchant import __version__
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
        "notebook", help="Start a stateful IPython-style notebook session."
    )
    notebook_parser.add_argument("file", nargs="?", type=Path, help="Optional .ipynb file.")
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


def _print_cell_result(result) -> None:
    for output in result.outputs:
        kind = output.get("output_type")
        if kind == "stream":
            target = sys.stderr if output.get("name") == "stderr" else sys.stdout
            print(output.get("text", ""), end="", file=target)
        elif kind in {"execute_result", "display_data"}:
            print(output.get("data", {}).get("text/plain", ""))
        elif kind == "error":
            print("".join(output.get("traceback", [])), file=sys.stderr, end="")


def _notebook(path: Path | None) -> int:
    if path is not None and path.suffix != ".ipynb":
        print("Error: notebook files must use the .ipynb extension.", file=sys.stderr)
        return 2
    try:
        if path is not None and path.exists():
            notebook = Notebook.load(path)
            print(f"Opened notebook: {path}")
        else:
            notebook = Notebook(path)
            if path is not None:
                print(f"New notebook: {path}")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Error opening notebook: {error}", file=sys.stderr)
        return 1

    print("PyInchant Notebook — stateful Python cells")
    print("Type :help for commands, :exit to quit.")
    pending: list[str] = []
    while True:
        try:
            line = input("...: " if pending else f"In [{notebook.execution_count + 1}]: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not pending and line.startswith(":"):
            command, _, argument = line[1:].partition(" ")
            argument = argument.strip()
            if command in {"exit", "quit"}:
                break
            if command == "help":
                print(
                    ":help                 Show commands\n"
                    ":exit                 Exit notebook\n"
                    ":save [file.ipynb]    Save notebook\n"
                    ":load file.ipynb      Load notebook\n"
                    ":markdown TEXT        Add a Markdown cell\n"
                    ":cells                List cells\n"
                    ":run-all              Execute saved code cells\n"
                    ":reset                Reset variables and history"
                )
            elif command == "save":
                destination = Path(argument) if argument else notebook.path
                if destination is None:
                    print("Choose a path: :save notebook.ipynb")
                else:
                    try:
                        print(f"Saved: {notebook.save(destination)}")
                    except (OSError, ValueError) as error:
                        print(f"Save failed: {error}", file=sys.stderr)
            elif command == "load":
                if not argument:
                    print("Usage: :load file.ipynb")
                else:
                    try:
                        notebook = Notebook.load(argument)
                        print(f"Loaded: {argument}")
                    except (OSError, ValueError, json.JSONDecodeError) as error:
                        print(f"Load failed: {error}", file=sys.stderr)
            elif command == "markdown":
                if argument:
                    notebook.add_markdown(argument)
                    print(f"Added Markdown cell ({len(notebook.cells)} total).")
                else:
                    print("Usage: :markdown Your **Markdown** text")
            elif command == "cells":
                for index, cell in enumerate(notebook.cells, 1):
                    label = "Markdown" if cell.cell_type == "markdown" else (
                        f"Code, In [{cell.execution_count}]"
                        if cell.execution_count is not None else "Code, not run"
                    )
                    preview = cell.source.splitlines()[0][:70] if cell.source else ""
                    print(f"{index}. {label}: {preview}")
            elif command == "run-all":
                for result in notebook.run_all():
                    print(f"Out [{result.execution_count}]:")
                    _print_cell_result(result)
            elif command == "reset":
                notebook.reset()
                print("Kernel reset. Notebook cells were kept.")
            else:
                print(f"Unknown command: :{command}. Type :help.")
            continue

        pending.append(line)
        source = "\n".join(pending)
        try:
            complete = codeop.compile_command(source, symbol="exec")
        except (SyntaxError, OverflowError, ValueError):
            complete = True
        if complete is None:
            continue
        if source.strip():
            _print_cell_result(notebook.execute_cell(source))
        pending.clear()

    if pending:
        print("Incomplete cell discarded.")
    if notebook.path is not None:
        try:
            notebook.save()
            print(f"Notebook saved: {notebook.path}")
        except OSError as error:
            print(f"Could not save notebook: {error}", file=sys.stderr)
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
    if args.command == "doctor":
        return _doctor()
    if args.command == "run":
        try:
            return _run_source(args.file)
        except (OSError, SyntaxError) as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    if args.command == "notebook":
        return _notebook(args.file)
    if args.command == "new":
        return _new_project(args.name)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

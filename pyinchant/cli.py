"""Command-line entry point for PyInchant."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pyinchant import __version__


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

    source = source_path.read_text(encoding="utf-8")
    code = compile(source, str(source_path), "exec")
    namespace = {"__name__": "__main__", "__file__": str(source_path)}
    exec(code, namespace)
    return 0


def _new_project(name: str) -> int:
    project_dir = Path(name)
    if project_dir.exists():
        print(f"Error: destination already exists: {project_dir}", file=sys.stderr)
        return 2

    project_dir.mkdir(parents=True)
    (project_dir / "main.pyi").write_text(
        'print("Hello from PyInchant!")\n',
        encoding="utf-8",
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
    if args.command == "new":
        return _new_project(args.name)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

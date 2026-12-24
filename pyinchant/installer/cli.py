"""Command-line installer for PyInchant."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from pyinchant.installer.core import install_from_source, installation_status, uninstall


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pyinchant-installer",
        description="Install, inspect, or remove PyInchant.",
    )
    commands = parser.add_subparsers(dest="command")
    install = commands.add_parser("install", help="Install from a local source checkout.")
    install.add_argument("source", nargs="?", default=str(Path.cwd()))
    install.add_argument("--user", action="store_true", help="Install into the user site.")
    commands.add_parser("uninstall", help="Remove PyInchant from this Python interpreter.")
    commands.add_parser("status", help="Show the active installation.")
    commands.add_parser("gui", help="Open the graphical installer.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "install":
        try:
            result = install_from_source(args.source, user=args.user)
        except (FileNotFoundError, ValueError) as error:
            print(f"Installer error: {error}", file=sys.stderr)
            return 2
        print(result.output)
        return result.returncode
    if args.command == "uninstall":
        result = uninstall()
        print(result.output)
        return result.returncode
    if args.command == "status":
        print(json.dumps(installation_status(), indent=2))
        return 0
    if args.command == "gui":
        from pyinchant.installer.gui import main as gui_main
        return gui_main()
    build_parser().print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Automatic built-in namespace for executed PyInchant source files."""

from __future__ import annotations

import math
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from pyinchant.runtime.native import native_backend, sum_ints


def build_namespace(source_path: str | Path) -> dict[str, Any]:
    """Build the globals dictionary supplied to a .pyi program.

    PyInchant implementation modules may use imports internally. Programs
    executed by this runtime receive PyInchant-owned built-ins automatically.
    """
    native = SimpleNamespace(backend=native_backend)
    return {
        "__name__": "__main__",
        "__file__": str(source_path),
        "__package__": None,
        "math": math,
        "sum_ints": sum_ints,
        "native": native,
    }


def execute_source(source: str, filename: str = "<string>") -> dict[str, Any]:
    """Compile and execute Python-compatible .pyi source in its runtime globals."""
    code = compile(source, filename, "exec")
    namespace = build_namespace(filename)
    exec(code, namespace)
    return namespace

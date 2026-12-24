"""Automatic built-in namespace for executed PyInchant source files."""

from __future__ import annotations

import json
import math
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from pyinchant.runtime import pjson as pjson_module
from pyinchant.runtime.native import (\n    dot_product,\n    matrix_add,\n    matrix_multiply,\n    matrix_transpose,\n    native_backend,\n    sum_ints,\n)


def build_namespace(source_path: str | Path) -> dict[str, Any]:
    """Build the globals dictionary supplied to a .pyi program."""
    native = SimpleNamespace(backend=native_backend)
    return {
        "__name__": "__main__",
        "__file__": str(source_path),
        "__package__": None,
        "json": json,
        "math": math,
        "native": native,
        "pjson": pjson_module,
        "sum_ints": sum_ints,
        "dot_product": dot_product,\n        "matrix_add": matrix_add,\n        "matrix_multiply": matrix_multiply,\n        "matrix_transpose": matrix_transpose,
    }


def execute_source(source: str, filename: str = "<string>") -> dict[str, Any]:
    """Compile and execute Python-compatible .pyi source in its runtime globals."""
    code = compile(source, filename, "exec")
    namespace = build_namespace(filename)
    exec(code, namespace)
    return namespace

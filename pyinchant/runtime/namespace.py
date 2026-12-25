"""Automatic built-in namespace for executed PyInchant source files."""

from __future__ import annotations

import json
import math
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from pyinchant.runtime import pjson as pjson_module
from pyinchant.runtime import mathx as mathx_module
from pyinchant.runtime import performance as performance_module
from pyinchant.runtime import web as web_module
from pyinchant.runtime.native import (
    dot_product,
    matrix_add,
    matrix_determinant,
    matrix_multiply,
    matrix_transpose,
    native_backend,
    sum_ints,
    sum_reals,
    dot_product_reals,
    vector_mean,
    vector_variance,
)


def build_namespace(source_path: str | Path) -> dict[str, Any]:
    """Build the globals dictionary supplied to a .pyi program."""
    native = SimpleNamespace(
        backend=native_backend,
        sum_ints=sum_ints,
        sum_reals=sum_reals,
        dot_product=dot_product,
        dot_product_reals=dot_product_reals,
        vector_mean=vector_mean,
        vector_variance=vector_variance,
        matrix_add=matrix_add,
        matrix_determinant=matrix_determinant,
        matrix_multiply=matrix_multiply,
        matrix_transpose=matrix_transpose,
    )
    math_api = {name: getattr(mathx_module, name) for name in mathx_module.__all__}
    return {
        "__name__": "__main__",
        "__file__": str(source_path),
        "__package__": None,
        "json": json,
        "math": math,
        "mathx": mathx_module,
        "performance": performance_module,
        "web": web_module,
        **{name: getattr(performance_module, name) for name in performance_module.__all__},
        "native": native,
        "pjson": pjson_module,
        "sum_ints": sum_ints,
        "sum_reals": sum_reals,
        "dot_product_reals": dot_product_reals,
        "vector_mean": vector_mean,
        "vector_variance": vector_variance,
        "dot_product": dot_product,
        "matrix_add": matrix_add,
        "matrix_determinant": matrix_determinant,
        "matrix_multiply": matrix_multiply,
        "matrix_transpose": matrix_transpose,
        **math_api,
    }


def execute_source(source: str, filename: str = "<string>") -> dict[str, Any]:
    """Compile and execute Python-compatible .pyi source in its runtime globals."""
    code = compile(source, filename, "exec")
    namespace = build_namespace(filename)
    exec(code, namespace)
    return namespace

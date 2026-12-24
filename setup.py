"""Optional native extension build configuration."""

from setuptools import Extension, setup

import sys

compile_args = ["/std:c++17"] if sys.platform == "win32" else ["-std=c++17"]

setup(
    ext_modules=[
        Extension(
            "pyinchant._native",
            sources=["native/src/pyinchant_native.cpp"],
            language="c++",
            extra_compile_args=compile_args,
            optional=True,
        )
    ]
)

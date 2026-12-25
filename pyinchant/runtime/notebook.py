"""Stateful IPython-style notebook kernel for PyInchant."""
from __future__ import annotations

import ast
import contextlib
import io
import json
from html.parser import HTMLParser
import traceback
import time
import timeit
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pyinchant.runtime.namespace import build_namespace


class HTML:
    """Explicit HTML display value for notebook rich output.

    Example: display(HTML("<table><tr><td>Value</td></tr></table>"))
    """

    def __init__(self, data: str) -> None:
        if not isinstance(data, str):
            raise TypeError("HTML content must be a string.")
        self.data = data

    def _repr_html_(self) -> str:
        return self.data

    def __repr__(self) -> str:
        return f"HTML({self.data!r})"


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def get_text(self) -> str:
        return "".join(self.parts)


def _mime_bundle(value: Any) -> dict[str, str]:
    html_method = getattr(value, "_repr_html_", None)
    if callable(html_method):
        html_value = html_method()
        if isinstance(html_value, str):
            extractor = _HTMLTextExtractor()
            extractor.feed(html_value)
            plain = extractor.get_text().strip() or repr(value)
            return {"text/plain": plain, "text/html": html_value}
    return {"text/plain": repr(value)}


@dataclass
class NotebookCell:
    cell_type: str
    source: str
    execution_count: int | None = None
    outputs: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        if self.cell_type == "markdown":
            return {"cell_type": "markdown", "metadata": {}, "source": self.source}
        return {
            "cell_type": "code", "execution_count": self.execution_count,
            "metadata": {}, "outputs": self.outputs, "source": self.source,
        }


@dataclass
class CellResult:
    execution_count: int
    success: bool
    outputs: list[dict[str, Any]]
    result: Any = None

    @property
    def text(self) -> str:
        parts = []
        for output in self.outputs:
            kind = output.get("output_type")
            if kind == "stream":
                parts.append(output.get("text", ""))
            elif kind in {"execute_result", "display_data"}:
                parts.append(output.get("data", {}).get("text/plain", ""))
            elif kind == "error":
                parts.extend(output.get("traceback", []))
        return "\n".join(str(part).rstrip("\n") for part in parts if part)


class Notebook:
    """Notebook kernel whose code cells share a persistent Python namespace."""

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path is not None else None
        self.cells: list[NotebookCell] = []
        self.execution_count = 0
        self.history: list[str] = []
        self.outputs: dict[int, Any] = {}
        self.namespace = build_namespace(str(self.path or "<notebook>"))
        self._install_helpers()

    def _install_helpers(self) -> None:
        self.namespace.update({"display": self.display, "HTML": HTML, "In": self.history, "Out": self.outputs})

    def add_code(self, source: str) -> NotebookCell:
        cell = NotebookCell("code", source)
        self.cells.append(cell)
        return cell

    def add_markdown(self, source: str) -> NotebookCell:
        cell = NotebookCell("markdown", source)
        self.cells.append(cell)
        return cell

    def display(self, *values: Any) -> None:
        active = self.namespace.get("__pyinchant_active_outputs__")
        if active is not None:
            for value in values:
                active.append({
                    "output_type": "display_data",
                    "data": _mime_bundle(value),
                    "metadata": {},
                })

    def _record_result(self, value: Any, count: int, captured: list[dict[str, Any]]) -> Any:
        if value is not None:
            captured.append({
                "output_type": "execute_result", "execution_count": count,
                "data": _mime_bundle(value), "metadata": {},
            })
            self.outputs[count] = value
        return value

    def _execute_python(
        self, source: str, count: int, captured: list[dict[str, Any]]
    ) -> Any:
        tree = ast.parse(source, filename=f"<cell {count}>", mode="exec")
        final = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
        if tree.body:
            module = ast.fix_missing_locations(ast.Module(body=tree.body, type_ignores=[]))
            exec(compile(module, f"<cell {count}>", "exec"), self.namespace)
        if final is not None:
            expression = ast.fix_missing_locations(ast.Expression(final.value))
            value = eval(compile(expression, f"<cell {count}>", "eval"), self.namespace)
            return self._record_result(value, count, captured)
        return None

    def _run_magic(self, source: str, count: int, captured: list[dict[str, Any]]) -> Any:
        """Run the supported, local IPython-style line and cell magics."""
        first, separator, remainder = source.partition("\n")
        command = first.strip()

        if command == "%%time":
            if not separator or not remainder.strip():
                raise ValueError("%%time needs Python code on the following lines.")
            started = time.perf_counter()
            value = self._execute_python(remainder, count, captured)
            elapsed = time.perf_counter() - started
            print(f"Wall time: {elapsed * 1000:.3f} ms")
            return value

        name, _, argument = command.partition(" ")
        argument = argument.strip()

        if name == "%who":
            names = sorted(
                key for key in self.namespace
                if not key.startswith("_") and key not in {"display", "In", "Out"}
            )
            print(" ".join(names) if names else "Interactive namespace is empty.")
            return None

        if name == "%whos":
            rows = []
            for key in sorted(self.namespace):
                if key.startswith("_") or key in {"display", "In", "Out"}:
                    continue
                value = self.namespace[key]
                preview = repr(value).replace("\n", " ")
                if len(preview) > 72:
                    preview = preview[:69] + "..."
                rows.append(f"{key:<20} {type(value).__name__:<18} {preview}")
            print("Variable              Type               Value")
            print("-" * 62)
            print("\n".join(rows) if rows else "Interactive namespace is empty.")
            return None

        if name == "%history":
            for index, entry in enumerate(self.history, start=1):
                print(f"{index}: {entry}")
            return None

        if name == "%time":
            if not argument:
                raise ValueError("Usage: %time <Python expression or statement>")
            started = time.perf_counter()
            value = self._execute_python(argument, count, captured)
            elapsed = time.perf_counter() - started
            print(f"Wall time: {elapsed * 1000:.3f} ms")
            return value

        if name == "%timeit":
            if not argument:
                raise ValueError("Usage: %timeit <Python statement>")
            timer = timeit.Timer(argument, globals=self.namespace)
            samples = timer.repeat(repeat=3, number=10)
            best = min(samples) / 10
            print(f"10 loops, best of 3: {best * 1_000_000:.3f} µs per loop")
            return None

        raise ValueError(
            f"Unknown PyInchant magic {name!r}. Supported: %time, %%time, "
            "%timeit, %who, %whos, %history."
        )

    def execute_cell(
        self,
        source: str,
        *,
        store: bool = True,
        cell_index: int | None = None,
    ) -> CellResult:
        if cell_index is not None:
            if not 0 <= cell_index < len(self.cells):
                raise IndexError("Notebook cell index is out of range.")
            cell = self.cells[cell_index]
            if cell.cell_type != "code":
                raise ValueError("Only code cells can be executed.")
            cell.source = source
        else:
            cell = self.add_code(source) if store else NotebookCell("code", source)
        self.execution_count += 1
        count = self.execution_count
        cell.execution_count = count
        captured: list[dict[str, Any]] = []
        stdout, stderr = io.StringIO(), io.StringIO()
        result_value = None
        success = True
        self.history.append(source)
        self._install_helpers()
        self.namespace["__pyinchant_active_outputs__"] = captured

        try:
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                if source.lstrip().startswith("%"):
                    result_value = self._run_magic(source, count, captured)
                else:
                    result_value = self._execute_python(source, count, captured)
        except Exception as error:
            success = False
            captured.append({
                "output_type": "error",
                "ename": type(error).__name__,
                "evalue": str(error),
                "traceback": traceback.format_exception(type(error), error, error.__traceback__),
            })
        finally:
            self.namespace.pop("__pyinchant_active_outputs__", None)
            if stdout.getvalue():
                captured.insert(0, {
                    "output_type": "stream", "name": "stdout", "text": stdout.getvalue(),
                })
            if stderr.getvalue():
                captured.append({
                    "output_type": "stream", "name": "stderr", "text": stderr.getvalue(),
                })

        cell.outputs = captured
        return CellResult(count, success, captured, result_value)

    def run_all(self) -> list[CellResult]:
        results = []
        for cell in self.cells:
            if cell.cell_type == "code":
                result = self.execute_cell(cell.source, store=False)
                cell.execution_count, cell.outputs = result.execution_count, result.outputs
                results.append(result)
        return results

    def reset(self) -> None:
        self.execution_count = 0
        self.history.clear()
        self.outputs.clear()
        self.namespace = build_namespace(str(self.path or "<notebook>"))
        self._install_helpers()
        for cell in self.cells:
            if cell.cell_type == "code":
                cell.execution_count, cell.outputs = None, []

    def save(self, path: str | Path | None = None) -> Path:
        destination = Path(path) if path is not None else self.path
        if destination is None:
            raise ValueError("A notebook path is required to save.")
        document = {
            "cells": [cell.to_dict() for cell in self.cells],
            "metadata": {"kernelspec": {
                "display_name": "PyInchant", "language": "python", "name": "pyinchant",
            }},
            "nbformat": 4, "nbformat_minor": 5,
        }
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        self.path = destination
        return destination

    @classmethod
    def load(cls, path: str | Path) -> "Notebook":
        source_path = Path(path)
        document = json.loads(source_path.read_text(encoding="utf-8"))
        if not isinstance(document, dict) or not isinstance(document.get("cells"), list):
            raise ValueError("Invalid notebook: expected a document with a cells array.")
        notebook = cls(source_path)
        for raw in document["cells"]:
            if not isinstance(raw, dict):
                continue
            source = raw.get("source", "")
            if isinstance(source, list):
                source = "".join(source)
            if not isinstance(source, str):
                raise ValueError("Invalid notebook cell source.")
            if raw.get("cell_type") == "markdown":
                notebook.add_markdown(source)
            elif raw.get("cell_type") == "code":
                cell = notebook.add_code(source)
                cell.execution_count = raw.get("execution_count")
                cell.outputs = raw.get("outputs", [])
        return notebook

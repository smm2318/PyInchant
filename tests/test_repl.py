from prompt_toolkit.document import Document

from pyinchant.repl import PyInchantCompleter
from pyinchant.runtime.notebook import Notebook


def _suggestions(notebook: Notebook, text: str) -> set[str]:
    completer = PyInchantCompleter(notebook)
    return {
        item.text
        for item in completer.get_completions(Document(text), None)
    }


def test_repl_completes_python_builtins_and_runtime_names() -> None:
    notebook = Notebook()
    assert "print" in _suggestions(notebook, "pri")
    assert "gcd" in _suggestions(notebook, "gc")


def test_repl_completes_shell_and_notebook_magics() -> None:
    notebook = Notebook()
    assert ":history" in _suggestions(notebook, ":his")
    assert "%timeit" in _suggestions(notebook, "%time")


def test_repl_completer_updates_from_live_namespace() -> None:
    notebook = Notebook()
    notebook.execute_cell("pyinchant_shell_value = 42")
    assert "pyinchant_shell_value" in _suggestions(notebook, "pyinchant_shell")


def test_repl_uses_notebook_kernel_for_state_and_magics() -> None:
    notebook = Notebook()
    first = notebook.execute_cell("answer = 40")
    second = notebook.execute_cell("answer + 2")
    magic = notebook.execute_cell("%who")

    assert first.success
    assert second.success
    assert "42" in second.text
    assert magic.success
    assert "answer" in magic.text

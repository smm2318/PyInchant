from pathlib import Path

from pyinchant.runtime.notebook import Notebook


def test_cells_share_a_persistent_namespace() -> None:
    notebook = Notebook()
    assert notebook.execute_cell("answer = 40").success
    result = notebook.execute_cell("answer + 2")
    assert result.success and result.result == 42
    assert result.text == "42"


def test_print_and_final_expression_are_captured() -> None:
    result = Notebook().execute_cell('print("hello")\n6 * 7')
    assert result.success
    assert result.text == "hello\n42"


def test_cell_error_does_not_destroy_kernel_state() -> None:
    notebook = Notebook()
    notebook.execute_cell("saved_value = 123")
    failed = notebook.execute_cell("1 / 0")
    recovered = notebook.execute_cell("saved_value")
    assert not failed.success and "ZeroDivisionError" in failed.text
    assert recovered.success and recovered.result == 123


def test_display_markdown_and_reset() -> None:
    notebook = Notebook()
    notebook.add_markdown("# Notes")
    result = notebook.execute_cell('display({"ready": True})')
    assert notebook.cells[0].cell_type == "markdown"
    assert result.outputs[0]["output_type"] == "display_data"
    notebook.reset()
    assert len(notebook.cells) == 2
    assert notebook.execution_count == 0


def test_ipynb_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "demo.ipynb"
    notebook = Notebook()
    notebook.add_markdown("# Demo")
    notebook.execute_cell("value = 21")
    notebook.execute_cell("value * 2")
    notebook.save(path)
    loaded = Notebook.load(path)
    assert len(loaded.cells) == 3
    assert loaded.run_all()[-1].result == 42

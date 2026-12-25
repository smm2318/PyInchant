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



def test_ipython_style_line_magics() -> None:
    notebook = Notebook()
    notebook.execute_cell("magic_value = 7")

    who = notebook.execute_cell("%who")
    assert who.success and "magic_value" in who.text

    whos = notebook.execute_cell("%whos")
    assert whos.success and "magic_value" in whos.text
    assert "int" in whos.text

    timed = notebook.execute_cell("%time magic_value * 6")
    assert timed.success and timed.result == 42
    assert "Wall time:" in timed.text

    timed_many = notebook.execute_cell("%timeit sum(range(5))")
    assert timed_many.success
    assert "10 loops, best of 3" in timed_many.text

    history = notebook.execute_cell("%history")
    assert history.success and "magic_value = 7" in history.text


def test_ipython_style_cell_magic_and_unknown_magic() -> None:
    notebook = Notebook()
    timed = notebook.execute_cell("%%time\ncell_value = 11\ncell_value * 2")
    assert timed.success and timed.result == 22
    assert "Wall time:" in timed.text

    unknown = notebook.execute_cell("%not_a_magic")
    assert not unknown.success
    assert "Unknown PyInchant magic" in unknown.text


def test_html_display_produces_html_and_plain_text_mime_types() -> None:
    notebook = Notebook()
    result = notebook.execute_cell(
        'display(HTML("<h2>Report</h2><table><tr><td>42</td></tr></table>"))'
    )

    assert result.success
    output = result.outputs[0]
    assert output["output_type"] == "display_data"
    assert output["data"]["text/html"].startswith("<h2>")
    assert "Report" in output["data"]["text/plain"]
    assert "42" in output["data"]["text/plain"]


def test_html_object_as_final_expression_has_rich_output() -> None:
    result = Notebook().execute_cell('HTML("<strong>Ready</strong>")')

    assert result.success
    assert result.outputs[0]["output_type"] == "execute_result"
    assert result.outputs[0]["data"]["text/html"] == "<strong>Ready</strong>"

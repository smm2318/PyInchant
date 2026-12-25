from pathlib import Path

import pytest

import pyinchant.cli as cli
from pyinchant.cli import main
from pyinchant.runtime import native_backend


def test_version_command(capsys) -> None:
    with pytest.raises(SystemExit) as result:
        main(["--version"])
    assert result.value.code == 0
    assert "0.1.0.dev0" in capsys.readouterr().out


def test_no_arguments_starts_interactive_shell(monkeypatch) -> None:
    calls = []
    monkeypatch.setattr(cli, "run_repl", lambda: calls.append("started") or 0)

    assert main([]) == 0
    assert calls == ["started"]


def test_run_python_compatible_pyi(tmp_path: Path, capsys) -> None:
    source = tmp_path / "hello.pyi"
    source.write_text('print("hello")' + chr(10), encoding="utf-8")
    assert main(["run", str(source)]) == 0
    assert capsys.readouterr().out.strip() == "hello"


def test_pyi_gets_runtime_builtins_without_imports(tmp_path: Path, capsys) -> None:
    source = tmp_path / "builtins.pyi"
    source.write_text(
        "print(sum_ints([10, 20, 30]))\n"
        "print(math.sqrt(144))\n"
        "print(native.backend())\n",
        encoding="utf-8",
    )

    assert main(["run", str(source)]) == 0

    output = capsys.readouterr().out.splitlines()
    assert output == ["60", "12.0", native_backend()]


def test_run_rejects_missing_file(tmp_path: Path) -> None:
    assert main(["run", str(tmp_path / "missing.pyi")]) == 2


def test_new_creates_starter_project(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    assert main(["new", "sample"]) == 0
    assert (tmp_path / "sample" / "main.pyi").is_file()
    assert (tmp_path / "sample" / "README.md").is_file()



def test_web_command_passes_options_to_server(monkeypatch, tmp_path) -> None:
    calls = []
    monkeypatch.setattr(
        "pyinchant.runtime.web.serve",
        lambda **kwargs: calls.append(kwargs),
    )

    assert main(["web", str(tmp_path), "--host", "127.0.0.1", "--port", "8123", "--no-browser"]) == 0
    assert calls == [{
        "directory": tmp_path,
        "host": "127.0.0.1",
        "port": 8123,
        "open_browser": False,
    }]

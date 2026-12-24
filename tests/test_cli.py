from pathlib import Path

from pyinchant.cli import main


def test_version_command(capsys) -> None:
    assert main(["--version"]) == 0
    assert "0.1.0.dev0" in capsys.readouterr().out


def test_run_python_compatible_pyi(tmp_path: Path, capsys) -> None:
    source = tmp_path / "hello.pyi"
    source.write_text('print("hello")\n', encoding="utf-8")
    assert main(["run", str(source)]) == 0
    assert capsys.readouterr().out.strip() == "hello"


def test_run_rejects_missing_file(tmp_path: Path) -> None:
    assert main(["run", str(tmp_path / "missing.pyi")]) == 2

from pathlib import Path
import tomllib

import pytest

from pyinchant.installer import core


def test_project_metadata_is_valid_toml() -> None:
    root = Path(__file__).resolve().parents[1]
    with (root / "pyproject.toml").open("rb") as project_file:
        data = tomllib.load(project_file)
    assert data["project"]["scripts"]["pyinchant"] == "pyinchant.cli:main"
    assert data["project"]["scripts"]["pyinchant-installer"] == "pyinchant.installer.cli:main"


def test_validate_source_accepts_repository_root() -> None:
    root = Path(__file__).resolve().parents[1]
    assert core.validate_source(root) == root


def test_validate_source_rejects_missing_project_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="pyproject.toml"):
        core.validate_source(tmp_path)


def test_validate_source_rejects_missing_package(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='sample'\n", encoding="utf-8")
    (tmp_path / "pyinchant").mkdir()
    with pytest.raises(FileNotFoundError, match="pyinchant package"):
        core.validate_source(tmp_path)


def test_install_from_source_invokes_active_interpreter(monkeypatch, tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='sample'\n", encoding="utf-8")
    package = tmp_path / "pyinchant"
    package.mkdir()
    (package / "__init__.py").write_text('"""Sample package."""\n', encoding="utf-8")
    captured = {}

    def fake_run(command):
        captured["command"] = command
        return core.InstallationResult(tuple(command), 0, "installed")

    monkeypatch.setattr(core, "_run", fake_run)
    result = core.install_from_source(tmp_path)
    assert result.succeeded
    assert captured["command"][:4] == [core.sys.executable, "-m", "pip", "install"]
    assert captured["command"][-1] == str(tmp_path.resolve())


def test_install_from_source_supports_user_site(monkeypatch, tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='sample'\n", encoding="utf-8")
    package = tmp_path / "pyinchant"
    package.mkdir()
    (package / "__init__.py").write_text('"""Sample package."""\n', encoding="utf-8")
    captured = []
    monkeypatch.setattr(
        core, "_run",
        lambda command: captured.extend(command) or core.InstallationResult(tuple(command), 0, ""),
    )
    core.install_from_source(tmp_path, user=True)
    assert "--user" in captured


def test_installer_cli_exposes_commands(capsys) -> None:
    from pyinchant.installer.cli import main

    assert main(["status"]) == 0
    assert '"installed"' in capsys.readouterr().out

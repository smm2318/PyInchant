"""Cross-platform installation operations used by the GUI and CLI."""

from __future__ import annotations

from dataclasses import dataclass
from importlib import metadata, util
from pathlib import Path
import subprocess
import sys


@dataclass(frozen=True)
class InstallationResult:
    command: tuple[str, ...]
    returncode: int
    output: str

    @property
    def succeeded(self) -> bool:
        return self.returncode == 0


def _run(command: list[str]) -> InstallationResult:
    completed = subprocess.run(
        command,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    return InstallationResult(tuple(command), completed.returncode, completed.stdout)


def validate_source(source: str | Path) -> Path:
    path = Path(source).expanduser().resolve()
    if not path.is_dir():
        raise FileNotFoundError(f"Source directory does not exist: {path}")
    if not (path / "pyproject.toml").is_file():
        raise FileNotFoundError(f"No pyproject.toml found in: {path}")
    package_dir = path / "pyinchant"
    if not package_dir.is_dir() or not (package_dir / "__init__.py").is_file():
        raise FileNotFoundError(f"No valid pyinchant package found in: {path}")
    return path


def install_from_source(source: str | Path, *, user: bool = False) -> InstallationResult:
    """Install PyInchant from a local checkout into the active interpreter."""
    path = validate_source(source)
    command = [sys.executable, "-m", "pip", "install", "--upgrade"]
    if user:
        command.append("--user")
    command.append(str(path))
    return _run(command)


def uninstall() -> InstallationResult:
    """Uninstall PyInchant from the active interpreter."""
    return _run([sys.executable, "-m", "pip", "uninstall", "--yes", "pyinchant"])


def installation_status() -> dict[str, str | bool]:
    """Describe the package visible to the active interpreter."""
    try:
        version = metadata.version("pyinchant")
        installed = True
    except metadata.PackageNotFoundError:
        version = "Not installed"
        installed = False
    return {
        "installed": installed,
        "version": version,
        "python": sys.executable,
        "python_version": sys.version.split()[0],
        "native_module_available": util.find_spec("pyinchant._native") is not None
        if util.find_spec("pyinchant") is not None
        else False,
    }

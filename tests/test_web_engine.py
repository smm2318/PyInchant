from __future__ import annotations

import threading
from urllib.request import urlopen

import pytest

from pyinchant.runtime.web import create_server


def test_create_server_serves_project_files(tmp_path) -> None:
    (tmp_path / "index.html").write_text("<h1>PyInchant Web</h1>", encoding="utf-8")
    server = create_server(tmp_path, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        host, port = server.server_address[:2]
        with urlopen(f"http://{host}:{port}/") as response:
            body = response.read().decode("utf-8")
        assert "<h1>PyInchant Web</h1>" in body
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_create_server_rejects_missing_directory(tmp_path) -> None:
    with pytest.raises(FileNotFoundError):
        create_server(tmp_path / "missing")


def test_create_server_rejects_file_as_root(tmp_path) -> None:
    file_path = tmp_path / "index.html"
    file_path.write_text("hello", encoding="utf-8")
    with pytest.raises(NotADirectoryError):
        create_server(file_path)


@pytest.mark.parametrize("port", [-1, 65536, True, "8000"])
def test_create_server_rejects_invalid_port(tmp_path, port) -> None:
    with pytest.raises(ValueError):
        create_server(tmp_path, port=port)



def test_web_namespace_is_available_without_import() -> None:
    from pyinchant.runtime.namespace import build_namespace
    from pyinchant.runtime.web import serve

    assert build_namespace("example.pyi")["web"].serve is serve


def test_public_api_exposes_web_namespace() -> None:
    import pyinchant

    assert pyinchant.web.serve is not None

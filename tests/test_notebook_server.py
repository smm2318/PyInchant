from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

from pyinchant.notebook_server import create_server
from pyinchant.runtime.notebook import Notebook


def _request(url: str, method: str = "GET", token: str | None = None, payload=None):
    headers = {}
    data = None
    if token is not None:
        headers["X-Pyinchant-Token"] = token
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            return response.status, response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode("utf-8")


def test_browser_notebook_page_and_state_api() -> None:
    server = create_server(Notebook(), port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:" + str(server.server_address[1])
    try:
        status, page = _request(base + "/")
        assert status == 200
        assert "PyInchant Notebook" in page
        assert 'src="/logo.svg"' in page
        logo_status, logo = _request(base + "/logo.svg")
        assert logo_status == 200
        assert "<svg" in logo
        assert "Run all" in page
        assert "highlightPython" in page
        assert "acceptSuggestion" in page
        assert "function renderMarkdown" in page
        assert "function safeNotebookHTML" in page
        assert "rich-output" in page
        assert "cell._editing" in page
        assert "✓ Render" in page
        assert 'id="saveAsBtn"' in page
        assert 'event.key==="Tab"' in page
        assert 'event.key==="Enter"' in page
        assert 'const TOKEN = "' in page
        assert 'const TOKEN = ""' not in page
        status, state = _request(base + "/api/state")
        assert status == 200
        assert json.loads(state)["cells"] == []
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_browser_notebook_requires_session_token_for_changes() -> None:
    server = create_server(Notebook(), port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:" + str(server.server_address[1])
    try:
        status, _ = _request(base + "/api/add-code", "POST", payload={})
        assert status == 403
        status, state = _request(
            base + "/api/add-code", "POST",
            token=server.notebook_token, payload={},
        )
        assert status == 200
        assert len(json.loads(state)["cells"]) == 1
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_browser_execute_updates_existing_cell_without_duplicating() -> None:
    notebook = Notebook()
    notebook.add_code("")
    server = create_server(notebook, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:" + str(server.server_address[1])
    try:
        status, result = _request(
            base + "/api/execute", "POST",
            token=server.notebook_token,
            payload={"index": 0, "source": "40 + 2"},
        )
        assert status == 200
        data = json.loads(result)
        assert data["success"] is True
        assert len(notebook.cells) == 1
        assert notebook.cells[0].outputs[0]["data"]["text/plain"] == "42"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)



def test_markdown_cells_render_in_place_and_are_never_executed() -> None:
    notebook = Notebook()
    markdown = notebook.add_markdown("# Heading\\n\\n**Bold text**")
    server = create_server(notebook, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:" + str(server.server_address[1])
    try:
        status, page = _request(base + "/")
        assert status == 200
        assert "function renderMarkdown" in page
        assert "markdown-preview" in page
        status, result = _request(
            base + "/api/execute", "POST",
            token=server.notebook_token,
            payload={"index": 0, "source": "print('must not run')"},
        )
        assert status == 400
        assert "Only code cells can be executed" in json.loads(result)["error"]
        assert markdown.outputs == []
        status, result = _request(
            base + "/api/run-all", "POST",
            token=server.notebook_token,
            payload={"cells": [markdown.to_dict()]},
        )
        assert status == 200
        data = json.loads(result)
        assert data["results"] == []
        assert data["state"]["cells"][0]["cell_type"] == "markdown"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)

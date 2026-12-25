"""Local web development server for PyInchant.

The first Web Engine increment serves a project directory over HTTP using only
the Python standard library. The default bind address is loopback-only.
"""

from __future__ import annotations

import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import TypeAlias

PathLike: TypeAlias = str | Path


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        """Keep the terminal output focused on the server lifecycle."""


def create_server(
    directory: PathLike = ".",
    host: str = "127.0.0.1",
    port: int = 8000,
) -> ThreadingHTTPServer:
    """Create a threaded static-file server without starting its event loop."""
    root = Path(directory).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Web root does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Web root is not a directory: {root}")
    if not isinstance(port, int) or isinstance(port, bool) or not 0 <= port <= 65535:
        raise ValueError("port must be an integer between 0 and 65535")
    if not isinstance(host, str) or not host.strip():
        raise ValueError("host must be a non-empty string")

    handler = partial(_QuietHandler, directory=str(root))
    server = ThreadingHTTPServer((host, port), handler)
    server.daemon_threads = True
    return server


def serve(
    directory: PathLike = ".",
    host: str = "127.0.0.1",
    port: int = 8000,
    open_browser: bool = True,
) -> None:
    """Serve a website directory until Ctrl+C is pressed.

    The default host is 127.0.0.1, so the development server is not exposed
    to other devices on the network unless the caller explicitly changes it.
    """
    server = create_server(directory=directory, host=host, port=port)
    address, actual_port = server.server_address[:2]
    url_host = f"[{address}]" if ":" in address else address
    url = f"http://{url_host}:{actual_port}/"
    print(f"PyInchant Web Engine serving {Path(directory).expanduser().resolve()}")
    print(f"Local URL: {url}")
    print("Press Ctrl+C to stop.")
    if open_browser:
        try:
            webbrowser.open(url)
        except webbrowser.Error:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping PyInchant Web Engine...")
    finally:
        server.shutdown()
        server.server_close()


__all__ = ["create_server", "serve"]

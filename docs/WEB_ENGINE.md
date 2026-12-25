# PyInchant Web Engine v1

The first Universal Development increment provides a local static website server.
It uses only the Python standard library and works with ordinary HTML, CSS,
JavaScript, images, and other files in a project directory.

## Start a website

From a terminal:

```powershell
pyinchant web
pyinchant web .\site
pyinchant web .\site --port 8080
pyinchant web .\site --no-browser
```

The server binds to `127.0.0.1` by default and opens the local site in the
default browser. Press Ctrl+C to stop it. To intentionally make the server
available on another interface, pass an explicit `--host` value.

## Use it from a .pyi program

PyInchant's runtime provides the `web` namespace without an import:

```python
web.serve("site", port=8000)
```

For a regular Python file, use the one-import API:

```python
import pyinchant

pyinchant.web.serve("site", port=8000)
```

## Current scope

- Threaded local HTTP development server.
- Serves static project files from a selected directory.
- Configurable host and port.
- Optional automatic browser launch.
- No third-party web-server dependency.

This is the foundation of the Universal Development Engine, not a complete
application framework. Dynamic routes, request handlers, templates, backend
APIs, project scaffolding, production builds, and desktop/mobile packaging are
separate future increments. Do not expose the development server to the public
internet as a production hosting solution.

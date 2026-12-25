# PyInchant Notebook

PyInchant includes a local browser-based notebook interface powered by its
stateful Python kernel. It is inspired by IPython/Jupyter and stores documents
in the standard JSON-based `.ipynb` format.

## Launch the browser interface

From a terminal:

```powershell
pyinchant notebook
```

PyInchant starts a local-only web server and opens the notebook in your default
browser at `http://127.0.0.1:8765/`. Keep the terminal window open while using
the notebook. Press `Ctrl+C` in that terminal to stop it.

Open an existing notebook:

```powershell
pyinchant notebook analysis.ipynb
```

Choose a different port or keep the browser from opening automatically:

```powershell
pyinchant notebook --port 9000
pyinchant notebook --no-browser
```

## Browser features

- Display the PyInchant purple brand logo in the notebook header.
- Add Python code cells and Markdown cells. Markdown cells render as formatted content in place (headings, paragraphs, emphasis, links, lists, quotes, rules, and fenced code); use Edit to change the source and Render to replace the editor with the rendered view. Markdown is never sent to the Python kernel and creates no execution output.
- Run a cell with its Run button or `Shift+Enter`.
- Run every code cell in order.
- See `print()` output, final expression values, and tracebacks below cells. Use `display(HTML("<h2>Report</h2>"))` to render rich HTML, including formatted text and tables, directly in a cell output. HTML output is sanitized in the browser: scripts, event handlers, styles, embedded media, and unapproved elements/attributes are removed.
- Keep variables and functions alive between cell executions.
- Save and open `.ipynb` files; Save writes to `notebook.ipynb` by default, Save As chooses a path, and Ctrl+S saves quickly.
- Python syntax highlighting, built-in suggestions (for example `pri` → `print`), function snippets, automatic bracket/quote pairing, indentation with Tab, and indentation continuation after `:`.
- IPython-style magic commands: `%time` times a Python expression or statement, `%%time` times a whole cell, and `%timeit` benchmarks a statement (10 loops, 3 repeats). Use `%who` to list variables, `%whos` to inspect variable types/values, and `%history` to show executed input history. These are local kernel features; shell-execution magics are intentionally not included.
- Reset the kernel while keeping the notebook cells.

The browser page communicates with the local Python kernel. Code is executed by
the Python process on your computer, not by a remote service. The server binds
to loopback only and requires a per-session request token.

## Current scope

This is the first browser UI release. Rich HTML/image display, plotting,
interactive widgets, cell reordering/deletion, shell-execution magics, remote kernels,
and a full JupyterLab extension ecosystem are not implemented yet.

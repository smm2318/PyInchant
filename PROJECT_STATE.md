# PyInchant Project State

Last updated: 2026-12-24

## Identity

- Name: PyInchant
- Repository: https://github.com/smm2318/PyInchant
- Default branch: main
- Visibility: Public
- Project model: Hybrid framework + runtime
- Source format: Extended Python using .pyi
- Platforms: Windows, Linux, macOS
- Installer direction: CLI + GUI
- Package ecosystem: pip / PyPI compatible

## Non-negotiable design principles

- Keep syntax close to ordinary Python.
- Make PyInchant built-ins available in its runtime without repetitive imports.
- Load heavyweight capabilities only when needed.
- Preserve Python and pip interoperability.
- Keep the public API in Python and use C/C++ selectively for measured hot paths.
- Native extensions must be optional and have Python fallbacks.
- Do not advertise planned engines as implemented.
- Work directly on main; do not introduce extra branches or pull-request workflows.

## Data format decisions

- Standard JSON support is required and remains available through the runtime's json built-in.
- PJSON v1 uses standard JSON syntax with a fixed top-level envelope:
  - $meta: optional metadata object.
  - $schema: optional schema object.
  - $data: required application payload.
- PJSON v1 documents are valid JSON text.
- The initial schema validator supports object, array, string, integer, number, boolean, and null types; required, properties, additionalProperties=false, items, enum, minimum, maximum, minLength, and maxLength.
- The validator is a documented subset, not full JSON Schema compatibility.
- pjson.to_json(document) exports the $data payload as ordinary JSON.
- The PJSON runtime API is available to .pyi programs without imports.

## Planned capability engines

1. Advanced Math
2. Performance
3. Universal Development (websites, apps, language interoperability, build)
4. AI
5. Database, Deploy & GitHub
6. Network
7. Security
8. Testing
9. Debugging
10. UI
11. File
12. Automation
13. Data
14. Plugins
15. Logging & Monitoring
16. Web & Data Formats (JSON, .pjson, HTML, CSS)

## Milestones

- M0 — Project Foundation: in progress
- M1 — Installer: in progress (custom Tkinter GUI and CLI preview implemented)
- M2 — Core & Runtime: in progress
- M3 — Compiler: not started
- M4 — Package System: not started
- M5 — Extended Python and capability engines: not started
- M6 — Release 1.0: not started

## Implemented foundation

- Python package metadata in pyproject.toml
- Package skeleton for core, runtime, compiler, and engines
- CLI commands: --version, doctor, new, run
- Python-compatible .pyi bootstrap runner
- Starter project generation
- Initial tests for package, CLI, source execution, project creation, and native API fallback
- Optional C++17 extension using the CPython C API
- Native checked integer summation, vector dot-product, and integer matrix add/multiply/transpose kernels
- Native arithmetic and matrix loops release the GIL after converting Python inputs to native integer buffers
- Python-facing native API with automatic arbitrary-precision Python fallback
- Runtime namespace injection for .pyi programs, with no PyInchant imports required in user source
- Initial runtime built-ins: sum_ints, dot_product, vector_mean, vector_variance, matrix_determinant, matrix_add, matrix_multiply, matrix_transpose, math, native.backend(), json, and pjson
- PJSON v1 envelope, parser, serializer, and limited schema validator
- PJSON v1 format documentation and tests
- Native engine architecture documentation
- Custom cross-platform Tkinter installer GUI with purple PyInchant identity, source-folder picker, progress indicator, status check, install and uninstall actions
- Installer CLI for local-source install, status, uninstall, and GUI launch
- Installer core validates source checkouts and installs into the active Python interpreter
- Installer documentation and focused tests
- GitHub Actions test matrix for Python 3.11–3.13 on Ubuntu, Windows, and macOS

## Important limitations

- The .pyi runner currently accepts Python-compatible syntax only.
- The extended-language compiler does not exist yet.
- PJSON validation implements only the documented v1 subset; it is not full JSON Schema.
- The 16 capability engines are planned; they are not implemented yet.
- The native extension currently accelerates integer vector and matrix operations; it is not a general accelerator.
- The C++ extension and cross-platform builds still require complete CI verification.
- The installer GUI requires a Python build with Tk support; it is a source-run preview, not yet a signed standalone installer executable.

## Next steps

1. Verify the import-free runtime namespace and PJSON tests on the full CI matrix.
2. Complete M0 with cross-platform quality checks and repository structure review.
3. Expand PJSON only through explicitly specified, backward-compatible additions.
4. Benchmark the C++ numeric kernels against their Python fallbacks.
5. Package and test the installer on Windows, Linux, and macOS; then add release artifacts.
6. Start M3 compiler work after runtime contracts are stable.

## Installer repair — 2026-12-24

- Fixed malformed project-script metadata in pyproject.toml: the two console-script entries are now separate valid TOML assignments.
- Reworked the GUI layout with a persistent bottom action bar, a clearer PyInchant header, and an in-window scrollable installation log.
- Long pip tracebacks are shown in the log instead of a giant modal error dialog, so the Install and Uninstall controls remain available.
- Added a TOML parsing regression test for the package metadata.


## Advanced Math increment — native vector statistics

- Added C++17 implementations for arithmetic mean and population variance.
- Variance uses Welford's online algorithm to reduce numerical cancellation.
- Python facade validates non-empty finite real-number inputs and keeps a pure-Python fallback.
- Both operations are injected into .pyi globals without imports.
- Added tests for ordinary values, generators, empty input, non-finite values, and import-free execution.
- These are foundational statistics operations, not a claim that the full Advanced Math engine is complete.


## Advanced Math increment — exact matrix determinant

- Added `matrix_determinant(matrix)` to the public import-free .pyi runtime namespace.
- C++17 implementation uses fraction-free Bareiss elimination and checks intermediate int64 arithmetic.
- Python fallback uses the same exact elimination strategy with arbitrary-precision integers.
- Supports row swaps, singular matrices, and square matrices of integer values.
- Added tests for 1x1, 2x2, 3x3, singular matrices, row swaps, non-square input, large integers, and import-free execution.
- Corrected literal escaped newline artifacts in the native engine documentation.


## Advanced Math expansion — broad v1 surface

- Added runtime/mathx.py with arithmetic, number theory, combinatorics, statistics, vector math, matrix math, algebra, numerical methods, geometry, elementary functions and constants.
- Injected the mathx namespace and its public functions directly into .pyi globals without imports.
- Added domain-level tests and documentation describing coverage and numerical accuracy boundaries.
- The existing top-level matrix_determinant remains the exact integer C++/Python implementation; mathx.matrix_determinant is a floating-point general matrix operation.
- Symbolic algebra, arbitrary-precision decimal/complex matrices, FFT, GPU arrays, differential equations and optimization remain future extensions.

- Added optional C++17 GCD and signed-int64 primality kernels, exposed through the Python facade with arbitrary-precision fallback and used by mathx.gcd/is_prime.


## Public one-import API — 2026-12-24

- Added a public package-level API so ordinary `.py` users need only `import pyinchant`.
- Exposed the Advanced Math API directly as `pyinchant.gcd(...)`, `pyinchant.mean(...)`, and the other documented math functions/constants.
- Exposed grouped namespaces: `pyinchant.mathx`, `pyinchant.pjson`, `pyinchant.json`, `pyinchant.math`, and `pyinchant.native`.
- Exposed native-backed operations at package level and under `pyinchant.native`, without exposing C++ implementation imports to users.
- Kept the `.pyi` experience unchanged: PyInchant runtime capabilities remain automatically injected with zero imports.
- Added regression tests for the one-import API, grouped namespaces, native facade, and package-level operations.
- Updated README with a dedicated standard-`.py` quickstart.
- CI execution is required before calling this API fully verified.


## Performance Engine v1 — 2026-12-24

- Added `pyinchant/runtime/performance.py` using Python standard-library components only.
- Added reusable high-resolution `Timer` context manager and one-shot `measure`.
- Added repeatable `benchmark` reports with warmups, raw samples, min/median/mean/max, standard deviation, and calls-per-second.
- Added `benchmark_many`, `compare_benchmarks`, and `speedup` utilities.
- Added cProfile-based `profile` reports with top function rows.
- Added bounded LRU `memoize` / `cached`, per-function `cache_info`, and `clear_caches`.
- Added lazy iterable `chunked`.
- Added ordered thread-pool `parallel_map` for I/O-bound tasks and process-pool `process_map` for picklable CPU-bound tasks.
- Injected the full Performance Engine public API into `.pyi` globals with no imports.
- Exposed the same APIs through the single standard-Python import: `import pyinchant`.
- Added tests, a complete usage guide, and `examples/performance.pyi`.
- Added C++17 compensated real-number summation and real-vector dot-product kernels. Both release the GIL after Python input conversion and use Neumaier compensation for improved cancellation behavior.
- Added Python wrappers that validate finite real inputs, use the optional native kernels, and fall back to `math.fsum` when the extension is unavailable or a native result overflows.
- Exposed `fast_sum` and `fast_dot` through both `.pyi` built-ins and the one-import API; the `pyinchant.native` facade also exposes the underlying operations.
- C++ speed claims remain unverified until cross-platform CI and representative benchmarks complete.
- CI has not yet been confirmed for this increment.


## Test-suite repair — 2026-12-24

- Fixed import-free runtime regression tests that accidentally embedded literal backslash-n sequences instead of actual line breaks in source strings.
- Tightened installer source validation: a checkout must contain both the `pyinchant/` directory and its `__init__.py`, not merely an empty directory.
- Updated installer tests to distinguish an invalid empty package directory from a valid minimal package.
- These changes address the five failures reported by the Windows Python 3.14.8 run (four test-source/namespace execution failures and one installer validation failure). The test suite and native compilation still require a fresh CI run before being marked green.


## Notebook Engine v1 — 2026-12-25

- Added a stateful notebook kernel: variables and functions persist across code cells.
- Added IPython-style automatic display of the final expression, stdout/stderr capture, explicit display(), input history (In), and output history (Out).
- Cell exceptions are captured as notebook error outputs and do not terminate the kernel; later cells can continue using earlier state.
- Added Markdown and code cells, reset, sequential run-all, and JSON .ipynb load/save.
- Added the terminal notebook command: pyinchant notebook [file.ipynb], with multiline input and commands for help, save, load, Markdown, listing cells, run-all, reset, and exit.
- Exposed Notebook, NotebookCell, and CellResult through the one-import pyinchant API.
- Added focused tests for state persistence, output capture, error recovery, display, .ipynb round trips, and reset.
- This is a terminal-first notebook kernel; browser UI, rich HTML/image rendering, widgets, plotting integration, shell magics, and remote kernels remain future work.


## Browser Notebook UI v1 — 2026-12-25

- Replaced the terminal-only notebook launch flow with a local browser interface: \`pyinchant notebook\` starts the Python kernel server and opens the default browser.
- Added a responsive notebook page with code and Markdown cells, run-cell (Shift+Enter), run-all, output/error rendering, save/open .ipynb, and kernel reset.
- Added a local-only HTTP server bound to 127.0.0.1, a random per-session request token, Host/Origin checks, request-size limits, and no external frontend dependencies.
- Browser execution uses the existing Notebook kernel; existing code cells are updated in place rather than duplicated.
- Added \`--port\` and \`--no-browser\` CLI options.
- Added API/UI tests covering page serving, state retrieval, session-token enforcement, and execution of an existing cell.
- Current UI limitations: no rich HTML/image output, plotting, widgets, cell reordering/deletion, shell magics, remote kernels, or full JupyterLab extension compatibility.


## Browser Notebook Editor Upgrade — 2026-12-25

- Added a lightweight in-browser Python syntax-highlighting layer without external CDN dependencies.
- Added completion suggestions for common built-ins and Python constructs; typing a prefix such as `pri` offers `print`, and Tab/Enter accepts a selected suggestion.
- Added automatic closing pairs for brackets and quotes, four-space Tab indentation, and indentation continuation after a colon.
- Added direct Save to `notebook.ipynb` for untitled notebooks, Save As, and Ctrl+S.
- Added browser-page regression assertions for the editor and save controls.
- Browser editor remains a lightweight starter editor, not a full language server or IDE; completions are curated rather than context-aware.

## Browser Notebook Markdown Rendering — 2026-12-25

- Markdown cells now render formatted content in place instead of displaying raw Markdown source beside the editor.
- Added a lightweight safe renderer for headings, paragraphs, bold/italic/strikethrough, inline and fenced code, ordered/unordered lists, blockquotes, horizontal rules, and HTTP(S) links.
- Markdown cells open in rendered view; Edit switches back to the source editor and Render replaces the editor with the formatted view.
- Markdown cells are never sent to the Python execution endpoint and are excluded from Run all; they do not create execution counts or output blocks.
- Added browser-page and API regression coverage for in-place rendering and execution isolation.
- The renderer intentionally supports a documented Markdown subset; it does not load external scripts or render raw HTML.


## Browser Notebook Branding — 2026-12-25

- Replaced the placeholder “P” badge in the browser notebook header with the PyInchant purple logo mark.
- Added a repository-owned SVG asset at `pyinchant/assets/notebook-logo.svg` and a same-origin `/logo.svg` route; the notebook does not depend on a local external image file or third-party host.
- Added a regression test for the logo markup and SVG route.


## IPython-style Notebook Magics — 2026-12-25

- Added local line magics `%time`, `%timeit`, `%who`, `%whos`, and `%history`.
- Added the `%%time` cell magic for timing a complete multi-line code cell.
- Magic execution shares the persistent notebook namespace and uses the existing stdout/result/error output capture.
- Unknown magic commands return a normal notebook error instead of crashing the kernel.
- Added tests for variable inspection, history, timing output, cell timing, and unknown magic handling.
- Shell-execution magics are intentionally excluded; this increment does not add a route for running arbitrary operating-system commands.


## Interactive Terminal Shell — 2026-12-25

- Running `pyinchant` with no subcommand now launches the PyInchant Interactive Shell (REPL); existing subcommands remain available.
- Added a Prompt Toolkit terminal editor with Python syntax highlighting through Pygments, purple prompt styling, live completion for Python keywords, built-ins, PyInchant runtime names, shell commands, and notebook magics.
- Added automatic closing pairs for brackets and quotes, multiline input, Enter-to-execute for complete statements, and continuation for incomplete compound statements.
- Reused the existing stateful Notebook kernel so variables, final-expression display, errors, history, and supported IPython-style magic commands are consistent with the browser notebook.
- Added shell commands `:help`, `:history`, `:reset`, `:clear`, `:exit`, and `:quit`.
- Added Prompt Toolkit and Pygments as package dependencies, focused REPL tests, and an interactive-shell guide.
- Browser notebook remains available as a separate `pyinchant notebook` command.
- GitHub Actions must complete successfully before this milestone is considered CI-verified.


## Terminal Auto-Pairing Compatibility Fix — 2026-12-25

- Fixed a runtime exception in the REPL auto-pair key handler: `prompt_toolkit.document.Document` does not expose `char_after_cursor` or `char_before_cursor`.
- The handler now uses the supported `text_after_cursor` and `text_before_cursor` properties, preserving automatic bracket/quote pairing and skip-over behavior.
- Added regression tests for inserting `()`, skipping an existing closing delimiter, and quote handling after an identifier.
- CI verification is pending; do not treat this fix as green until GitHub Actions completes.


## Browser Notebook Rich HTML Output — 2026-12-25

- Added an `HTML` display object with `_repr_html_()` support in the notebook kernel.
- `display(HTML(...))` and a final `HTML(...)` expression now produce both `text/html` and `text/plain` MIME representations.
- The browser notebook renders HTML output in the cell output area, including common formatting and table elements.
- Added a browser-side allowlist sanitizer: scripts, event handlers, arbitrary attributes, styles, embedded media, and unapproved elements are not copied into the rendered output.
- Exposed `HTML` through the public `import pyinchant` API and the import-free notebook runtime namespace.
- Added kernel and browser-page regression tests and documented the supported usage.
- This is HTML rich output, not yet image display, plotting, or interactive widgets. CI must complete before this milestone is considered verified.


## Universal Development — Web Engine v1 — 2026-12-25

- Started the Universal Development Engine after the Advanced Math and Performance foundations.
- Added `pyinchant.runtime.web` with a threaded static-file development server built on the Python standard library.
- Added `web.serve(directory, host, port, open_browser)` to the import-free `.pyi` runtime namespace and the ordinary `import pyinchant` API.
- Added the `pyinchant web [directory]` CLI command with host, port, and no-browser options.
- The server binds to `127.0.0.1` by default; exposing it on other interfaces requires an explicit host.
- Added tests for serving files, invalid roots, and port validation, plus `docs/WEB_ENGINE.md`.
- Scope is intentionally v1 static development serving. Dynamic routes, templates, APIs, production builds, and desktop/mobile packaging remain future work.

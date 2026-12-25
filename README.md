# PyInchant

**Python simplicity, PyInchant power.**

PyInchant is an ambitious cross-platform Python framework and runtime designed to make powerful development capabilities feel natural and simple.

The project aims to extend Python with an optional `.pyi` execution format, a friendly developer experience, and integrated engines for mathematics, performance, web and app development, AI, databases, networking, security, testing, debugging, files, automation, data, plugins, monitoring, and web/data formats.

> **Project status:** Early development — M0 (Project Foundation), with initial runtime foundations under development.

## Design principles

- **Familiar Python:** Keep everyday code close to standard Python.
- **Simple by default:** Powerful features should have short, discoverable APIs.
- **No mandatory imports for built-ins:** PyInchant's own runtime exposes its built-in capabilities without repetitive imports in `.pyi` programs. Standard `.py` programs need only one `import pyinchant` statement to access the public API.
- **Progressive loading:** Heavy engines should load only when needed.
- **Hybrid implementation:** Keep APIs and orchestration in Python; use optional C/C++ extensions for measured performance-critical work.
- **Safe fallback:** Native extensions are optional and have Python implementations as fallbacks.
- **Python compatibility:** Preserve access to the Python ecosystem and avoid needless reinvention.
- **Cross-platform:** Target Windows, Linux, and macOS.
- **Transparent behavior:** Optimizations must preserve program behavior; conversions must report unsupported or lossy constructs.

## Project decisions

| Area | Decision |
|---|---|
| Project type | Hybrid framework + runtime |
| Source format | Extended Python using `.pyi` |
| Native implementation | Python first, optional C/C++ extensions |
| Installer | CLI + GUI |
| Package ecosystem | pip / PyPI compatibility |
| Platforms | Windows, Linux, macOS |
| Data format | Standard JSON + extended `.pjson` |
| Repository | Public |
| Main development branch | `main` |

## Using PyInchant from ordinary Python

If you prefer regular `.py` files instead of `.pyi`, PyInchant has a one-import public API. Write exactly one import, then access its capabilities through the `pyinchant` namespace:

```python
import pyinchant

print(pyinchant.gcd(84, 30))
print(pyinchant.mean([12, 14, 16, 18]))
print(pyinchant.math.sqrt(144))

record = pyinchant.pjson.dumps({"name": "Example"})
print(pyinchant.pjson.loads(record)["$data"])

print(pyinchant.native.backend())
```

The same single import exposes standard `json` as `pyinchant.json`, the standard `math` module as `pyinchant.math`, PyInchant's extended math toolkit as `pyinchant.mathx`, and the native facade as `pyinchant.native`. Native implementation details stay behind that facade.

You do not need separate imports such as `from pyinchant.runtime...` or imports for individual PyInchant engines.

## Initial runtime built-ins

A `.pyi` program receives PyInchant's initial runtime namespace automatically. No
PyInchant import is required:

```python
print(sum_ints([10, 20, 30]))
print(dot_product([1, 2, 3], [4, 5, 6]))
print(matrix_add([[1, 2]], [[3, 4]]))
print(matrix_multiply([[1, 2]], [[3], [4]]))
print(matrix_transpose([[1, 2, 3], [4, 5, 6]]))
print(math.sqrt(144))
print(native.backend())
```

Standard `json` and PyInchant's `pjson` are also available without imports:

```python
record = pjson.dumps(
    {"name": "Example", "age": 12},
    metadata={"title": "Profile"},
    schema={
        "type": "object",
        "required": ["name"],
        "properties": {"name": {"type": "string"}}
    }
)
print(pjson.loads(record)["$data"]["name"])
print(json.dumps({"ready": True}))
```

These are initial runtime foundations, not the complete built-in capability system.

## Advanced Math Engine

The first broad mathematics toolkit is available through the automatic `mathx`
namespace and direct no-import functions in `.pyi` programs. It includes
arithmetic, number theory, combinatorics, statistics, vector and matrix
operations, algebra, numerical methods, geometry, trigonometry, logarithms,
and common mathematical constants. The C++17 extension accelerates integer
GCD and int64 primality checks; Python fallbacks preserve support for larger
integers. See [Advanced Math documentation](docs/ADVANCED_MATH.md) for the
implemented API and numerical limitations.

```python
print(gcd(84, 30))
print(primes_up_to(30))
print(mean([12, 14, 16, 18]))
print(matrix_inverse([[4, 7], [2, 6]]))
print(quadratic_roots(1, -3, 2))
print(integrate_simpson(sin, 0, PI))
print(circle_area(5))
```

## PJSON v1

PJSON is a JSON-based document format with a fixed top-level envelope:

- `$meta`: optional metadata object.
- `$schema`: optional schema object.
- `$data`: required application data.

The initial validator supports a documented subset of schema keywords. It is not full
JSON Schema compatibility. `pjson.to_json(document)` exports the `$data` payload as
ordinary JSON. See [PJSON v1 specification](docs/PJSON_V1.md).

## Performance Engine v1

The first Performance Engine release adds high-resolution timers, repeatable benchmarks, callable profiling, bounded LRU memoization, cache inspection and clearing, iterable chunking, thread-based mapping for I/O-bound tasks, process-based mapping for CPU-bound Python tasks, and benchmark comparison. These tools are available as automatic `.pyi` built-ins and through the one-import API (`pyinchant.benchmark`, `pyinchant.Timer`, etc.). The orchestration layer uses the Python standard library. Optional C++17 kernels add compensated real-number summation and dot products through `fast_sum` and `fast_dot`, with `math.fsum` fallbacks. Thread pools are not presented as a general CPU speedup under the CPython GIL, and process pools document their pickling and platform constraints. See [Performance Engine documentation](docs/PERFORMANCE_ENGINE.md).

```python
report = benchmark(sum, range(10_000), repeat=5)
print(report["median_seconds"])

@memoize(maxsize=256)
def calculate(value):
    return value * value

print(cache_info(calculate))
print(fast_sum([1e16, 1.0, -1e16]))
print(fast_dot([1.5, 2.0], [2.0, 3.0]))
print(parallel_map(abs, [-1, -2, -3], workers=2))
```

For ordinary `.py` files, keep the single import:

```python
import pyinchant

report = pyinchant.benchmark(sum, range(10_000), repeat=5)
print(report["median_seconds"])
```

## Native engine bootstrap

The optional native module is written in C++17 and connects through the CPython C API. It currently provides checked integer summation, vector dot products, GCD, primality testing, mean and variance, and integer matrix determinant, addition, multiplication, and transpose. Native arithmetic loops release the GIL, while the Python facade preserves arbitrary-precision integer behavior through fallbacks. See [Native Engine Architecture](docs/NATIVE_ENGINE.md).

## Planned capability areas

1. Advanced Math Engine
2. Performance Engine
3. Universal Development Engine (websites, applications, builds, language conversion)
4. AI Engine
5. Database, Deploy & GitHub Engine
6. Network Engine
7. Security Engine
8. Testing Engine
9. Debug Engine
10. UI Engine
11. File Engine
12. Automation Engine
13. Data Engine
14. Plugin Engine
15. Logging & Monitoring Engine
16. Web & Data Format Engine (JSON, extended .pjson, HTML, CSS)

These are design goals, not claims that the features are already implemented.

## Development roadmap

- **M0 — Project Foundation:** repository structure, metadata, documentation, and development standards.
- **M1 — Installer:** cross-platform CLI and GUI installer foundations.
- **M2 — Core & Runtime:** built-in namespace, runtime lifecycle, and Python integration.
- **M3 — Compiler:** lexer, parser, transformer, and `.pyi` execution.
- **M4 — Package System:** pip-compatible package workflows.
- **M5 — Extended Python:** carefully selected language and runtime extensions.
- **M6 — Release 1.0:** stability, documentation, installers, and release process.

## Important compatibility note

The `.pyi` suffix is commonly used by the Python ecosystem for type stub files. PyInchant currently keeps `.pyi` as its chosen source format, but editor, type-checker, packaging, and tooling interoperability must be tested and documented before release.

## Development

The project is in early development. Runtime commands and public APIs will be added incrementally and documented only when implemented.

## License

MIT. See [LICENSE](LICENSE).

## Installer preview

PyInchant now includes a custom purple desktop installer and a CLI installer.
Run the GUI from a source checkout:

```bash
python -m pyinchant.installer gui
```

The installer can install from the selected local checkout, inspect the active
Python installation, and uninstall PyInchant. See
[Installer Guide](pyinchant/installer/README.md) for CLI usage and limitations.


## PyInchant Notebook v1

PyInchant now includes a stateful browser notebook inspired by IPython and Jupyter. Variables and functions persist between cells, the final expression
is displayed automatically, output and errors are captured per cell, and
notebooks can be saved as JSON-based `.ipynb` documents.

Start a new notebook or open an existing one:

```bash
pyinchant notebook
pyinchant notebook analysis.ipynb
```

Use the browser toolbar to add Code/Markdown cells, run one cell with Shift+Enter,
run all cells, reset the kernel, and open/save `.ipynb` files. The server binds
only to localhost and runs code in the local Python process. See the
[Notebook Guide](docs/NOTEBOOK.md) for details and current limitations.


## PyInchant Interactive Shell

Run `pyinchant` without a subcommand to open the colorful terminal REPL.
It provides live Python syntax highlighting, completion for built-ins and
PyInchant runtime names, automatic bracket/quote pairing, multiline input,
persistent variables, final-expression display, and the same notebook-style
magic commands. Use `:help` inside the shell for its commands.

The browser notebook remains available with `pyinchant notebook`.
See the [Interactive Shell Guide](docs/INTERACTIVE_SHELL.md).


## Universal Development — Web Engine v1

PyInchant's first web-development capability can serve a website directory locally:

```powershell
pyinchant web
pyinchant web .\site --port 8080
```

It serves HTML, CSS, JavaScript, and static assets using the Python standard
library, binds to localhost by default, and can open the browser automatically.
In a `.pyi` program, use `web.serve("site")` without imports. In a regular
`.py` program, use `import pyinchant` and then
`pyinchant.web.serve("site")`. See [Web Engine guide](docs/WEB_ENGINE.md).

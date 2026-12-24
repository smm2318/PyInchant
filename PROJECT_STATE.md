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

- Standard JSON support is required.
- .pjson is the planned PyInchant-specific extended data format.
- Its intended direction includes richer metadata and schema support.
- Exact syntax and validation semantics remain to be specified before implementation.
- PJSON must retain a clear interoperability path to standard JSON.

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
- M1 — Installer: not started
- M2 — Core & Runtime: in progress (initial import-free namespace implemented)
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
- Python-facing native API with automatic Python fallback
- Runtime namespace injection for .pyi programs, with no PyInchant imports required in user source
- Initial runtime built-ins: sum_ints(...), math, and native.backend()
- Native engine architecture documentation
- GitHub Actions test matrix for Python 3.11–3.13 on Ubuntu, Windows, and macOS

## Important limitations

- The .pyi runner currently accepts Python-compatible syntax only.
- The extended-language compiler does not exist yet.
- The 16 capability engines are planned; they are not implemented yet.
- PJSON syntax and schema-validation semantics are not implemented or finalized yet.
- The native extension currently demonstrates the integration boundary with one small integer-summing operation; it is not a general accelerator.
- The C++ extension and cross-platform builds still require complete CI verification.

## Next steps

1. Verify the import-free runtime namespace on the full CI matrix.
2. Complete M0 with cross-platform quality checks and repository structure review.
3. Specify the .pjson v1 syntax and schema-validation contract, then implement it with JSON interoperability.
4. Continue M2 runtime built-ins while keeping native acceleration optional.
5. Start M1 installer architecture and installation lifecycle.
6. Start M3 compiler work after runtime contracts are stable.

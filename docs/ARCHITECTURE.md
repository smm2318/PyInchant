# PyInchant Architecture

## Product shape

PyInchant is a hybrid Python framework and runtime. It should remain familiar to Python developers while adding integrated capabilities through a carefully controlled runtime and toolchain.

## Layers

1. Core: shared configuration, errors, environment inspection, and stable contracts.
2. Runtime: source execution, built-in namespace, lifecycle, and optional engine loading.
3. Compiler: .pyi lexer, parser, transformer, diagnostics, and compatibility checks.
4. CLI: project creation, execution, environment diagnostics, packages, and build workflows.
5. Installer: command-line and graphical installation for supported platforms.
6. Engines: independently designed capability areas.
7. Python interoperability: CPython integration and pip/PyPI compatibility.

## Import-free built-ins

PyInchant-owned built-ins should be available in a .pyi runtime without repetitive imports. This does not mean every optional dependency is bundled or loaded at startup. Heavy engines should load on demand, and third-party packages remain manageable through pip-compatible workflows.

## Source format

.pyi is the chosen PyInchant source extension. The compiler must initially preserve standard Python behavior and add extensions incrementally. The extension is also used by Python type-stub tooling, so editor and type-checker interoperability is an explicit compatibility risk to test.

## Performance requirements

Optimizations must preserve observable program behavior. Optional native compilation or parallel execution must be measurable, explainable, and have a safe fallback.

## Cross-platform requirements

The first release targets Windows, Linux, and macOS. Platform-specific functionality must be isolated behind adapters and tested on all three operating-system families.

## Current implementation boundary (M0)

The CLI supports version reporting, environment diagnostics, starter project creation, and execution of Python-compatible .pyi files. This is a bootstrap path, not the completed PyInchant runtime or compiler.

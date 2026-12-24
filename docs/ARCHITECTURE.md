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

## Hybrid Python and native implementation

The default implementation language is Python. Small, isolated C or C++ extensions
may handle operations where profiling demonstrates a meaningful performance benefit.
The first native integration uses C++17 and the CPython C API.

The Python-facing implementation API must remain usable when the native extension is
unavailable. Native builds are optional, and each accelerated operation must have a
tested Python fallback. Native code must not become a requirement for using the framework.

See [NATIVE_ENGINE.md](NATIVE_ENGINE.md) for the current bridge and its limitations.

## Import-free built-ins

PyInchant-owned built-ins are injected into the global namespace of every executed
.pyi program. A program does not need to import PyInchant modules to use them.

The initial runtime namespace provides:
- `sum_ints(...)`: integer summation using the optional native implementation when
  available, with Python's arbitrary-precision behavior as fallback.
- `math`: Python's standard math module.
- `native.backend()`: a diagnostic for the active integer-summation backend.
- `json`: Python's standard JSON module.
- `pjson`: PyInchant's PJSON v1 parser, serializer, and schema validator.

This is an initial runtime foundation, not the complete built-in library. The
implementation modules may use Python imports internally; the no-import rule applies
to source code written by PyInchant users. Heavy engines should load on demand, and
third-party packages remain manageable through pip-compatible workflows.

## PJSON v1

PJSON documents use JSON syntax and a fixed object envelope:
- `$meta`: optional metadata object.
- `$schema`: optional schema object.
- `$data`: required application payload.

The data envelope avoids collisions between PJSON control keys and user payload keys.
The initial validator supports object, array, string, integer, number, boolean, and
null types; required/properties/additionalProperties for objects; items for arrays;
enum; numeric minimum/maximum; and string minLength/maxLength.

This is a deliberately limited schema subset, not full JSON Schema compatibility.
`pjson.to_json(document)` exports only the `$data` payload to standard JSON.
See [PJSON_V1.md](PJSON_V1.md) for the normative v1 contract.

## Source format

.pyi is the chosen PyInchant source extension. The compiler must initially preserve standard Python behavior and add extensions incrementally. The extension is also used by Python type-stub tooling, so editor and type-checker interoperability is an explicit compatibility risk to test.

## Performance requirements

Optimizations must preserve observable program behavior. Optional native compilation or parallel execution must be measurable, explainable, and have a safe fallback. Native code should be added after profiling, not merely because a feature can be written in C++.

## Cross-platform requirements

The first release targets Windows, Linux, and macOS. Platform-specific functionality must be isolated behind adapters and tested on all three operating-system families.

## Current implementation boundary

The CLI supports version reporting, environment diagnostics, starter project creation,
and execution of Python-compatible .pyi files with an initial import-free runtime
namespace. The runtime includes a first PJSON v1 implementation and a small optional
native integer-summing bridge. These are foundation components, not the completed
PyInchant runtime, compiler, or capability engines.

# Native Engine

PyInchant uses a hybrid implementation strategy: its public APIs and most runtime
coordination stay in Python, while performance-critical operations may be
implemented in native code.

## Current implementation

- Native language: C++17.
- Python integration: CPython C API.
- Extension module: \`pyinchant._native\`.
- Python facade: \`pyinchant.runtime.native\`.
- Native operations: \`sum_ints(values)\` and \`dot_product(left, right)\`.
- Build behavior: the extension is optional. If a C++ compiler is unavailable
  or the extension cannot be built, installation continues and Python
  implementations remain available.

## Import-free .pyi API

PyInchant injects its built-ins into the execution namespace. User programs do
not need to import PyInchant modules:

\`\`\`python
print(sum_ints([10, 20, 30]))
print(dot_product([1, 2, 3], [4, 5, 6]))
print(native.backend())
\`\`\`

The explicit Python facade is an implementation API for testing and integration;
it is not required in ordinary .pyi source files.

## Numeric behavior and safety

Both operations accept integer iterables. The C++ kernels use signed 64-bit
integers and check addition and multiplication overflow. The Python facade
falls back to Python's arbitrary-precision integers when inputs or intermediate
results exceed the native range. Dot-product inputs must have equal lengths.

The extension converts Python sequences while holding the GIL, then releases
the GIL for the native arithmetic loops. This keeps Python object access safe
while allowing other Python threads to run during the numeric kernel.

## Design rules

1. Keep the public Python API independent of the native implementation.
2. Keep native modules focused on measurable compute-heavy operations.
3. Never make a native compiler mandatory for a pure-Python installation.
4. Preserve Python behavior through a tested fallback.
5. Check integer overflow before it can invoke undefined C++ behavior.
6. Keep platform-specific compiler flags isolated in the build configuration.

## Current limitations

This is a small native numeric kernel, not a general-purpose compiler or
automatic Python-to-C++ translator. The extension currently accelerates two
integer operations; broader acceleration requires benchmarks and additional
cross-platform tests.

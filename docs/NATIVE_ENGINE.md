# Native Engine

PyInchant uses a hybrid implementation strategy: its public APIs and most runtime
coordination stay in Python, while performance-critical operations may be
implemented in native code.

## Initial implementation

- Native language: C++17.
- Python integration: CPython C API.
- Extension module: `pyinchant._native`.
- Python facade: `pyinchant.runtime.native`.
- Initial operation: `sum_ints(values)`.
- Build behavior: the extension is optional. If a C++ compiler is unavailable
  or the extension cannot be built, installation continues and the Python
  implementation remains available.

## Public API

```python
from pyinchant.runtime.native import native_available, native_backend, sum_ints

print(native_backend())       # "c++" or "python"
print(native_available())     # True or False
print(sum_ints([10, 20, 30])) # 60
```

The PyInchant runtime will expose stable built-ins later. This module is an
explicit bootstrap API for the first native integration step.

## Numeric behavior

The C++ implementation uses signed 64-bit integers. The Python facade routes
values outside that range through Python's arbitrary-precision `sum`, so the
public operation does not lose Python integer range.

## Design rules

1. Keep the Python API independent of the native implementation.
2. Keep native modules small and focused.
3. Never make a native compiler mandatory for a pure-Python installation.
4. Add native code only after profiling identifies a meaningful bottleneck.
5. Test the same public behavior with and without the extension.
6. Keep platform-specific compiler flags isolated in the build configuration.

## Current limitations

This is the first native bridge, not a general-purpose compiler or automatic
Python-to-C++ translator. The initial operation demonstrates the integration
boundary; it is not evidence that all PyInchant engines are accelerated.

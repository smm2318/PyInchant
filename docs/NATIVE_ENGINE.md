# Native Engine

PyInchant uses a hybrid implementation strategy: its public APIs and most runtime
coordination stay in Python, while performance-critical operations may be
implemented in native code.

## Current implementation

- Native language: C++17.
- Python integration: CPython C API.
- Extension module: `pyinchant._native`.
- Python facade: `pyinchant.runtime.native`.
- Integer vector operations: `sum_ints(values)` and `dot_product(left, right)`.
- Real-number statistics: `vector_mean(values)` and `vector_variance(values)` (population variance).
- Matrix operations: `matrix_add(left, right)`, `matrix_multiply(left, right)`,
  `matrix_transpose(matrix)`, and `matrix_determinant(matrix)`.
- Build behavior: the extension is optional. If a C++ compiler is unavailable
  or the extension cannot be built, Python implementations remain available.

## Import-free .pyi API

PyInchant injects its built-ins into the execution namespace. User programs do
not need to import PyInchant modules:

```python
print(sum_ints([10, 20, 30]))
print(dot_product([1, 2, 3], [4, 5, 6]))
print(vector_mean([1, 2, 3, 4]))
print(vector_variance([2, 4, 4, 4, 5, 5, 7, 9]))
print(matrix_determinant([[1, 2], [3, 4]]))
print(matrix_add([[1, 2]], [[3, 4]]))
print(matrix_multiply([[1, 2]], [[3], [4]]))
print(matrix_transpose([[1, 2, 3], [4, 5, 6]]))
```

## Numeric behavior and safety

The native integer kernels use signed 64-bit values and check addition and
multiplication overflow before performing operations. The Python facade falls
back to Python's arbitrary-precision integers when inputs or intermediate
results exceed the native range.

Statistics accept non-empty iterables of finite real numbers; variance uses the population definition (division by N). The C++ variance kernel uses Welford's online algorithm.

`matrix_determinant` requires a square integer matrix and uses fraction-free Bareiss elimination. The native implementation checks intermediate overflow; the Python fallback preserves arbitrary-precision integer results.

`matrix_determinant` requires a square integer matrix and uses fraction-free Bareiss elimination. The native implementation checks intermediate overflow; the Python fallback preserves arbitrary-precision integer results.

Matrix inputs must be non-empty rectangular matrices containing integers.
Addition requires identical shapes. Multiplication requires the left matrix's
column count to equal the right matrix's row count. Transpose accepts any
non-empty rectangular matrix. Invalid shapes raise `ValueError`; non-integer
elements raise `TypeError`.

The extension converts Python objects while holding the GIL, then releases the
GIL during native arithmetic and transpose loops. Python object creation
happens after reacquiring the GIL.

## Design rules

1. Keep the public Python API independent of the native implementation.
2. Keep native modules focused on measurable compute-heavy operations.
3. Never make a native compiler mandatory for a pure-Python installation.
4. Preserve Python behavior through a tested fallback.
5. Check integer overflow before it can invoke undefined C++ behavior.
6. Keep platform-specific compiler flags isolated in the build configuration.

## Current limitations

This is a focused numeric engine, not a general-purpose compiler or automatic
Python-to-C++ translator. Matrix operations currently support integer matrices;
floating-point, complex, sparse, and GPU matrix backends are not implemented.
Performance claims require benchmarks on supported platforms.

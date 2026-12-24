# Advanced Math Engine

PyInchant exposes a broad mathematics toolkit without imports in .pyi files.
Use mathx for grouped access or call the public functions directly.

## Included domains

- Native C++17 fast paths: integer GCD and int64 primality testing (with arbitrary-precision Python fallback).\n- Arithmetic: gcd/lcm, factorial, Fibonacci, integer parity, sign, ceiling division, clamp and interpolation.
- Number theory: primality, prime sieve, prime factors, divisors, perfect numbers.
- Combinatorics: combinations and permutations (counts and generated values).
- Statistics: total, mean, median, mode(s), population/sample variance and standard deviation, percentile, covariance, correlation and normalization.
- Vectors: addition, subtraction, scaling, dot/cross product, magnitude, distance and normalization.
- Matrices: identity, addition, subtraction, scaling, transpose, multiplication, determinant, inverse and trace.
- Algebra/numerical methods: quadratic roots, Gaussian-elimination linear solver, bisection, numerical derivative and Simpson integration.
- Geometry: circle, rectangle, triangle and sphere formulas.
- Elementary functions: trigonometry, inverse trigonometry, roots, exponentials, logarithms, rounding, gamma, erf, hypot, fsum and constants.

## Example

```python
# No imports in .pyi programs
print(gcd(84, 30))
print(primes_up_to(30))
print(mean([12, 14, 16, 18]))
print(matrix_inverse([[4, 7], [2, 6]]))
print(quadratic_roots(1, -3, 2))
print(integrate_simpson(sin, 0, PI))
print(circle_area(5))
```

## Numerical boundaries

Integer number theory uses Python arbitrary-precision integers. Statistical and geometry
functions use Python numeric types. Matrix inverse, determinant in mathx, and linear
solving use floating-point arithmetic with partial pivoting. The existing top-level
matrix_determinant remains the exact integer implementation with C++ acceleration and
arbitrary-precision fallback. Numerical differentiation and integration are approximations.

This is a broad first mathematics surface, not literally every mathematical field.
Symbolic algebra, arbitrary-precision decimal/complex matrices, FFT, GPU arrays,
differential-equation solvers and optimization remain future extensions.

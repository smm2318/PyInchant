# PyInchant Advanced Math showcase
# No imports are required.

print("=== Number theory ===")
print("GCD:", gcd(84, 30))
print("LCM:", lcm(12, 18))
print("Prime:", is_prime(97))
print("Primes up to 30:", primes_up_to(30))
print("Prime factors of 360:", prime_factors(360))
print("Fibonacci(20):", fibonacci(20))

print("\n=== Statistics ===")
samples = [12, 14, 16, 18, 20]
print("Mean:", mean(samples))
print("Median:", median(samples))
print("Population variance:", variance(samples))
print("Standard deviation:", standard_deviation(samples))
print("90th percentile:", percentile(samples, 90))

print("\n=== Vectors and matrices ===")
print("Dot product:", vector_dot([1, 2, 3], [4, 5, 6]))
print("Cross product:", cross_product([1, 0, 0], [0, 1, 0]))
print("Matrix inverse:", matrix_inverse([[4, 7], [2, 6]]))
print("Exact integer determinant:", matrix_determinant([[1, 2], [3, 4]]))

print("\n=== Algebra and numerical methods ===")
print("Quadratic roots:", quadratic_roots(1, -3, 2))
print("Square root of 2:", root_bisection(lambda x: x*x - 2, 1, 2))
print("Integral of sin from 0 to PI:", integrate_simpson(sin, 0, PI))

print("\n=== Geometry ===")
print("Circle area (r=5):", circle_area(5))
print("3-4-5 triangle area:", triangle_area_heron(3, 4, 5))
print("Sphere volume (r=2):", sphere_volume(2))

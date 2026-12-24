# PyInchant Performance Engine — no imports required

with Timer("calculation") as timer:
    answer = sum(range(100_000))

print("Answer:", answer)
print("Elapsed:", timer.elapsed)

report = benchmark(sum, range(10_000), repeat=5, warmup=1)
print("Median:", report["median_seconds"])
print("Calls per second:", report["calls_per_second"])

print("Compensated sum:", fast_sum([1e16, 1.0, -1e16]))
print("Native backend:", native.backend())
print("Native sum:", native.sum_reals([1.0, 2.0, 3.0]))
print("Fast dot:", fast_dot([1.5, 2.0], [2.0, 3.0]))

@memoize(maxsize=128)
def square(value):
    return value * value

print(square(12))
print(square(12))
print("Cache:", cache_info(square))

print("Chunks:", list(chunked(range(10), 3)))
print("Parallel:", parallel_map(abs, [-1, -2, -3], workers=2))

profile_report = profile(sum, range(1000), top=5)
print("Profile calls:", profile_report["total_calls"])

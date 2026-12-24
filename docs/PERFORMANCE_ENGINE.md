# Performance Engine v1

PyInchant's first Performance Engine release provides measurement, profiling,
caching, batching, and parallel execution helpers. It is intentionally built
on the Python standard library, so it adds no mandatory runtime dependencies.

## Timing and benchmarking

```python
with Timer("load-data") as timer:
    data = load_data()

print(timer.elapsed)

report = benchmark(process_data, data, repeat=9, warmup=2)
print(report["median_seconds"])
print(report["calls_per_second"])
```

- `Timer` is a reusable high-resolution context manager.
- `measure(fn, *args, **kwargs)` runs once and returns the result and elapsed seconds.
- `benchmark(..., repeat=7, warmup=1)` returns raw samples and min/median/mean/max,
  standard deviation, and calls per second. It reports measurements; it does not
  promise that a function will become faster.
- `benchmark_many(cases, ...)` runs a named set of callables.
- `compare_benchmarks(results)` sorts benchmark reports by median duration.
- `speedup(before, after)` calculates a ratio; a value above 1 means the second
  duration was faster.

Benchmark caveats: run comparisons on the same machine under similar load, use
multiple repeats, and avoid drawing conclusions from tiny one-off differences.

## Profiling

```python
report = profile(render_page, request, top=15)
for row in report["functions"]:
    print(row["function"], row["cumulative_seconds"])
```

The report includes the return value, total call count, total runtime, and the
most expensive function rows. Profiling adds overhead, so use it to locate likely
hotspots rather than as a final performance measurement.

## Memoization and cache control

```python
@memoize(maxsize=512)
def expensive_lookup(key):
    return calculate(key)

value = expensive_lookup("item")
print(cache_info(expensive_lookup))
clear_caches(expensive_lookup)
clear_caches()  # clear every live PyInchant memoized function
```

`memoize` (also available as `cached`) uses a bounded least-recently-used
cache from the standard library. Arguments must be hashable. The wrapper also
provides the usual `cache_info()` and `cache_clear()` methods. Cache state is
process-local and is not persisted to disk.

## Batching and parallel work

```python
for group in chunked(records, 250):
    save_batch(group)

# Thread pool: usually best for I/O-bound work.
pages = parallel_map(fetch_page, urls, workers=12)

# Process pool: for CPU-bound Python functions; callable must be picklable.
scores = process_map(score_record, records, workers=4)
```

Both mapping functions preserve input order and return a list. Threads are useful
when tasks wait on network, disk, or other I/O. In ordinary GIL-enabled CPython,
threads do not generally accelerate CPU-heavy pure-Python code. Process pools can
use multiple CPU cores, but have startup, serialization, and memory costs; their
callables and arguments must be picklable and process creation should be launched
from a normal guarded application entry point on platforms that require it.

## Import-free and one-import access

In a `.pyi` program every public function above is injected into the runtime
namespace without an import:

```python
report = benchmark(sum, range(1000), repeat=5)
print(report["median_seconds"])
```

In a normal `.py` program use the single public import:

```python
import pyinchant

report = pyinchant.benchmark(sum, range(1000), repeat=5)
with pyinchant.Timer("calculation") as timer:
    answer = sum(range(1000))
print(timer.elapsed, answer)
```

## Native numeric fast paths

`fast_sum(values)` and `fast_dot(left, right)` route finite real-number
workloads through optional C++17 kernels when the extension is built. The native
loops use Neumaier compensated summation and release the GIL while processing
their converted numeric buffers. If the extension is unavailable, the Python
facade falls back to `math.fsum`. These functions do not promise to outperform
every Python workload: input conversion and native-call overhead can dominate
small inputs, so benchmark representative data on the target machine.

```python
print(fast_sum([1e16, 1.0, -1e16]))  # preserves the small middle term
print(fast_dot([1.5, 2.0], [2.0, 3.0]))
```

## Current boundaries

- This engine measures and organizes execution; it does not automatically
  rewrite or optimize arbitrary Python code.
- Profiling and timing are observational and add overhead.
- The process pool is subject to platform process-start rules and pickling.
- Native C++ kernels remain a separate optional backend; this engine does not
  claim every Python function is automatically accelerated.

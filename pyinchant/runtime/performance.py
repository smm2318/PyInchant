"""Performance tools: timing, profiling, caching, and parallel execution.

The module uses only the Python standard library. Thread-based mapping is aimed
at I/O-bound work; process-based mapping is available for CPU-bound Python work
when the callable and its arguments can be pickled.
"""
from __future__ import annotations

import cProfile
import functools
import io
import math
import pstats
import statistics
import threading
import time
import weakref
from collections import OrderedDict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Iterator

from pyinchant.runtime.native import sum_reals as _native_sum_reals
from pyinchant.runtime.native import dot_product_reals as _native_dot_product_reals


_cache_lock = threading.RLock()
_cached_functions: weakref.WeakSet = weakref.WeakSet()


@dataclass
class Timer:
    """Reusable high-resolution timer and context manager."""

    name: str = "timer"
    _started_at: float | None = None
    _elapsed: float = 0.0
    _running: bool = False

    def start(self) -> "Timer":
        if self._running:
            raise RuntimeError("timer is already running")
        self._started_at = time.perf_counter()
        self._running = True
        return self

    def stop(self) -> float:
        if not self._running or self._started_at is None:
            raise RuntimeError("timer is not running")
        self._elapsed += time.perf_counter() - self._started_at
        self._started_at = None
        self._running = False
        return self._elapsed

    def reset(self) -> "Timer":
        self._started_at = None
        self._elapsed = 0.0
        self._running = False
        return self

    @property
    def elapsed(self) -> float:
        if self._running and self._started_at is not None:
            return self._elapsed + time.perf_counter() - self._started_at
        return self._elapsed

    def __enter__(self) -> "Timer":
        return self.start()

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        self.stop()
        return False


def measure(fn: Callable, *args, **kwargs) -> dict[str, Any]:
    """Run a callable once and return its result and elapsed seconds."""
    started = time.perf_counter()
    result = fn(*args, **kwargs)
    elapsed = time.perf_counter() - started
    return {"result": result, "seconds": elapsed}


def benchmark(
    fn: Callable,
    *args,
    repeat: int = 7,
    warmup: int = 1,
    **kwargs,
) -> dict[str, Any]:
    """Benchmark a callable and return raw samples plus summary statistics."""
    if not callable(fn):
        raise TypeError("fn must be callable")
    if not isinstance(repeat, int) or isinstance(repeat, bool) or repeat < 1:
        raise ValueError("repeat must be a positive integer")
    if not isinstance(warmup, int) or isinstance(warmup, bool) or warmup < 0:
        raise ValueError("warmup must be a non-negative integer")

    for _ in range(warmup):
        fn(*args, **kwargs)

    samples = []
    for _ in range(repeat):
        started = time.perf_counter()
        fn(*args, **kwargs)
        samples.append(time.perf_counter() - started)

    average = statistics.fmean(samples)
    middle = statistics.median(samples)
    fastest = min(samples)
    slowest = max(samples)
    return {
        "function": getattr(fn, "__qualname__", repr(fn)),
        "repeat": repeat,
        "warmup": warmup,
        "samples": samples,
        "min_seconds": fastest,
        "median_seconds": middle,
        "mean_seconds": average,
        "max_seconds": slowest,
        "stdev_seconds": statistics.stdev(samples) if len(samples) > 1 else 0.0,
        "calls_per_second": (1.0 / average) if average > 0 else math.inf,
    }


def benchmark_many(
    cases: dict[str, Callable],
    *args,
    repeat: int = 7,
    warmup: int = 1,
    **kwargs,
) -> dict[str, dict[str, Any]]:
    """Benchmark named callables with the same arguments."""
    if not isinstance(cases, dict) or not cases:
        raise ValueError("cases must be a non-empty dictionary")
    return {
        name: benchmark(fn, *args, repeat=repeat, warmup=warmup, **kwargs)
        for name, fn in cases.items()
    }


def compare_benchmarks(results: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Rank benchmark results from fastest to slowest by median duration."""
    if not isinstance(results, dict):
        raise TypeError("results must be a dictionary")
    ranked = []
    for name, result in results.items():
        if "median_seconds" not in result:
            raise ValueError(f"benchmark result {name!r} has no median_seconds")
        ranked.append({
            "name": name,
            "median_seconds": result["median_seconds"],
            "calls_per_second": result.get("calls_per_second"),
        })
    return sorted(ranked, key=lambda item: item["median_seconds"])


def profile(
    fn: Callable,
    *args,
    top: int = 20,
    sort: str = "cumulative",
    **kwargs,
) -> dict[str, Any]:
    """Profile one callable and return the top function statistics."""
    if not callable(fn):
        raise TypeError("fn must be callable")
    if not isinstance(top, int) or isinstance(top, bool) or top < 1:
        raise ValueError("top must be a positive integer")
    profiler = cProfile.Profile()
    profiler.enable()
    try:
        result = fn(*args, **kwargs)
    finally:
        profiler.disable()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream).strip_dirs().sort_stats(sort)
    entries = []
    for (filename, line, function), values in list(stats.stats.items()):
        primitive_calls, total_calls, total_time, cumulative_time, _callers = values
        entries.append({
            "file": filename,
            "line": line,
            "function": function,
            "primitive_calls": primitive_calls,
            "calls": total_calls,
            "total_seconds": total_time,
            "cumulative_seconds": cumulative_time,
        })
    key = "cumulative_seconds" if sort in {"cumulative", "cumtime"} else "total_seconds"
    entries.sort(key=lambda item: item[key], reverse=True)
    stats.print_stats(top)
    return {
        "result": result,
        "total_calls": stats.total_calls,
        "total_seconds": stats.total_tt,
        "functions": entries[:top],
        "text": stream.getvalue(),
    }


def memoize(maxsize: int = 256):
    """Cache function results with an LRU limit; supports cache_info/cache_clear."""
    if maxsize is not None and (
        not isinstance(maxsize, int) or isinstance(maxsize, bool) or maxsize < 1
    ):
        raise ValueError("maxsize must be a positive integer or None")

    def decorate(fn: Callable):
        wrapped = functools.lru_cache(maxsize=maxsize)(fn)
        with _cache_lock:
            _cached_functions.add(wrapped)
        return wrapped

    return decorate


cached = memoize


def clear_caches(*functions: Callable) -> int:
    """Clear selected memoized functions, or every live PyInchant memoized function."""
    if functions:
        targets = functions
    else:
        with _cache_lock:
            targets = tuple(_cached_functions)
    cleared = 0
    for fn in targets:
        clear = getattr(fn, "cache_clear", None)
        if not callable(clear):
            raise TypeError("every argument must be a memoized function")
        clear()
        cleared += 1
    return cleared


def cache_info(fn: Callable) -> dict[str, int | None]:
    """Return hit, miss, current-size, and maximum-size counters for a memoized function."""
    info = getattr(fn, "cache_info", None)
    if not callable(info):
        raise TypeError("fn is not a PyInchant memoized function")
    result = info()
    return {
        "hits": result.hits,
        "misses": result.misses,
        "maxsize": result.maxsize,
        "currsize": result.currsize,
    }


def chunked(iterable: Iterable, size: int) -> Iterator[list]:
    """Yield an iterable in lists containing at most size items."""
    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
        raise ValueError("size must be a positive integer")
    chunk = []
    for item in iterable:
        chunk.append(item)
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk


def parallel_map(
    fn: Callable,
    iterable: Iterable,
    *,
    workers: int | None = None,
) -> list:
    """Map using threads; useful for I/O-bound tasks and preserves input order."""
    if not callable(fn):
        raise TypeError("fn must be callable")
    if workers is not None and (
        not isinstance(workers, int) or isinstance(workers, bool) or workers < 1
    ):
        raise ValueError("workers must be a positive integer or None")
    with ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(fn, iterable))


def process_map(
    fn: Callable,
    iterable: Iterable,
    *,
    workers: int | None = None,
    chunksize: int = 1,
) -> list:
    """Map using processes for CPU-bound work; fn and arguments must be picklable."""
    if not callable(fn):
        raise TypeError("fn must be callable")
    if workers is not None and (
        not isinstance(workers, int) or isinstance(workers, bool) or workers < 1
    ):
        raise ValueError("workers must be a positive integer or None")
    if not isinstance(chunksize, int) or isinstance(chunksize, bool) or chunksize < 1:
        raise ValueError("chunksize must be a positive integer")
    with ProcessPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(fn, iterable, chunksize=chunksize))


def fast_sum(values: Iterable[float]) -> float:
    """Sum finite real values through the optional C++ kernel or Python fallback."""
    return _native_sum_reals(values)


def fast_dot(left: Iterable[float], right: Iterable[float]) -> float:
    """Compute a real-vector dot product through the optional C++ kernel."""
    return _native_dot_product_reals(left, right)


def speedup(original_seconds: float, optimized_seconds: float) -> float:
    """Return the speedup ratio; values above 1 mean the second run was faster."""
    if original_seconds <= 0 or optimized_seconds <= 0:
        raise ValueError("durations must be positive")
    return original_seconds / optimized_seconds


__all__ = [
    "Timer",
    "measure",
    "benchmark",
    "benchmark_many",
    "compare_benchmarks",
    "profile",
    "memoize",
    "cached",
    "clear_caches",
    "cache_info",
    "chunked",
    "parallel_map",
    "process_map",
    "speedup",
    "fast_sum",
    "fast_dot",
]

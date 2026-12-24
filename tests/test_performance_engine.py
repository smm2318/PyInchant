import time

import pytest

from pyinchant.runtime import performance


def test_timer_context_and_manual_lifecycle():
    with performance.Timer("work") as timer:
        time.sleep(0.001)
    assert timer.elapsed > 0
    timer.reset().start()
    time.sleep(0.001)
    assert timer.stop() > 0
    with pytest.raises(RuntimeError):
        timer.stop()


def test_measure_and_benchmark_return_metrics():
    measured = performance.measure(lambda value: value * 2, 4)
    assert measured["result"] == 8
    assert measured["seconds"] >= 0

    result = performance.benchmark(lambda value: value + 1, 4, repeat=3, warmup=1)
    assert result["repeat"] == 3
    assert len(result["samples"]) == 3
    assert result["min_seconds"] <= result["median_seconds"] <= result["max_seconds"]
    assert result["calls_per_second"] > 0


def test_benchmark_many_and_comparison():
    results = performance.benchmark_many(
        {"slow": lambda: sum(range(20)), "fast": lambda: sum(range(5))},
        repeat=2,
        warmup=0,
    )
    ranked = performance.compare_benchmarks(results)
    assert {item["name"] for item in ranked} == {"slow", "fast"}


def test_profile_returns_result_and_function_rows():
    result = performance.profile(lambda: sum(range(100)), top=5)
    assert result["result"] == 4950
    assert result["total_calls"] > 0
    assert result["functions"]


def test_memoize_cache_info_and_clear():
    calls = []

    @performance.memoize(maxsize=2)
    def calculate(value):
        calls.append(value)
        return value * value

    assert calculate(4) == 16
    assert calculate(4) == 16
    assert calls == [4]
    assert performance.cache_info(calculate) == {
        "hits": 1, "misses": 1, "maxsize": 2, "currsize": 1
    }
    assert performance.clear_caches(calculate) == 1
    assert performance.cache_info(calculate)["currsize"] == 0


def test_clear_all_registered_caches():
    @performance.memoize()
    def first(value):
        return value

    @performance.memoize()
    def second(value):
        return value + 1

    first(1)
    second(1)
    assert performance.clear_caches() >= 2
    assert performance.cache_info(first)["currsize"] == 0
    assert performance.cache_info(second)["currsize"] == 0


def test_chunked_handles_generators_and_validation():
    assert list(performance.chunked((n for n in range(7)), 3)) == [
        [0, 1, 2], [3, 4, 5], [6]
    ]
    with pytest.raises(ValueError):
        list(performance.chunked([1], 0))


def test_parallel_map_preserves_order():
    assert performance.parallel_map(lambda value: value * 2, range(8), workers=3) == [
        0, 2, 4, 6, 8, 10, 12, 14
    ]


def test_process_map_top_level_callable():
    assert performance.process_map(abs, [-1, -2, 3], workers=2) == [1, 2, 3]


def test_speedup_validation():
    assert performance.speedup(2.0, 0.5) == 4.0
    with pytest.raises(ValueError):
        performance.speedup(0, 1)


def test_pyi_namespace_has_performance_without_import():
    from pyinchant.runtime.namespace import execute_source

    namespace = execute_source(
        "result = benchmark(abs, -5, repeat=2, warmup=0)\n"
        "parts = list(chunked(range(5), 2))\n"
        "mapped = parallel_map(abs, [-1, -2])\n"
    )
    assert namespace["result"]["repeat"] == 2
    assert namespace["parts"] == [[0, 1], [2, 3], [4]]
    assert namespace["mapped"] == [1, 2]


def test_fast_numeric_kernels_are_available_from_performance_engine():
    assert performance.fast_sum([1e16, 1.0, -1e16]) == pytest.approx(1.0)
    assert performance.fast_dot([1.5, 2.0], [2.0, 3.0]) == pytest.approx(9.0)


def test_native_fast_kernels_are_injected_without_import():
    from pyinchant.runtime.namespace import execute_source

    namespace = execute_source(
        "sum_result = fast_sum([1e16, 1.0, -1e16])\\n"
        "dot_result = fast_dot([1.5, 2.0], [2.0, 3.0])\\n"
        "native_sum = native.sum_reals([1.0, 2.0, 3.0])\\n"
    )
    assert namespace["sum_result"] == pytest.approx(1.0)
    assert namespace["dot_result"] == pytest.approx(9.0)
    assert namespace["native_sum"] == pytest.approx(6.0)

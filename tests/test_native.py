from pyinchant.runtime.native import native_available, native_backend, sum_ints


def test_native_backend_reports_a_supported_backend() -> None:
    assert native_backend() in {"c++", "python"}
    assert isinstance(native_available(), bool)


def test_sum_ints_handles_positive_and_negative_values() -> None:
    assert sum_ints([10, -3, 5]) == 12


def test_sum_ints_preserves_python_large_integer_behavior() -> None:
    huge = 2**100
    assert sum_ints([huge, 1]) == huge + 1


def test_sum_ints_accepts_generators() -> None:
    assert sum_ints(value for value in range(5)) == 10


def test_sum_ints_rejects_non_integer_values() -> None:
    try:
        sum_ints([1, "2"])
    except TypeError as error:
        assert "integers" in str(error)
    else:
        raise AssertionError("TypeError was not raised")

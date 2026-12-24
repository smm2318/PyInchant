import pytest

from pyinchant.runtime.native import (
    dot_product,
    native_available,
    native_backend,
    sum_ints,
)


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
    with pytest.raises(TypeError, match="integers"):
        sum_ints([1, "2"])


def test_dot_product_computes_integer_vectors() -> None:
    assert dot_product([1, 2, 3], [4, 5, 6]) == 32


def test_dot_product_handles_negative_values() -> None:
    assert dot_product([-2, 3], [4, -5]) == -23


def test_dot_product_preserves_arbitrary_precision() -> None:
    huge = 2**100
    assert dot_product([huge, 2], [3, huge]) == huge * 3 + huge * 2


def test_dot_product_accepts_generators() -> None:
    assert dot_product(iter([1, 2]), iter([3, 4])) == 11


def test_dot_product_requires_equal_lengths() -> None:
    with pytest.raises(ValueError, match="equal lengths"):
        dot_product([1, 2], [3])


def test_dot_product_rejects_non_integer_values() -> None:
    with pytest.raises(TypeError, match="integers"):
        dot_product([1], [1.5])



def test_dot_product_is_available_in_pyi_without_import(tmp_path, capsys) -> None:
    from pyinchant.runtime import execute_source

    source = "print(dot_product([1, 2, 3], [4, 5, 6]))\n"
    execute_source(source, str(tmp_path / "native_builtin.pyi"))
    assert capsys.readouterr().out.strip() == "32"

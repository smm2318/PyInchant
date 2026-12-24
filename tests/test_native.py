import pytest

from pyinchant.runtime.native import (
    dot_product,
    matrix_add,
    matrix_determinant,
    matrix_multiply,
    matrix_transpose,
    native_available,
    native_backend,
    sum_ints,
    vector_mean,
    vector_variance,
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


def test_matrix_add_computes_elementwise_sum() -> None:
    assert matrix_add([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[6, 8], [10, 12]]


def test_matrix_add_preserves_arbitrary_precision() -> None:
    huge = 2**100
    assert matrix_add([[huge]], [[huge]]) == [[huge * 2]]


def test_matrix_add_requires_identical_shapes() -> None:
    with pytest.raises(ValueError, match="identical shapes"):
        matrix_add([[1, 2]], [[3], [4]])


def test_matrix_transpose_handles_rectangular_matrices() -> None:
    assert matrix_transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]


def test_matrix_multiply_computes_product() -> None:
    assert matrix_multiply([[1, 2, 3], [4, 5, 6]], [[7, 8], [9, 10], [11, 12]]) == [
        [58, 64],
        [139, 154],
    ]


def test_matrix_multiply_preserves_arbitrary_precision() -> None:
    huge = 2**100
    assert matrix_multiply([[huge, huge]], [[2], [3]]) == [[huge * 5]]


def test_matrix_multiply_requires_compatible_dimensions() -> None:
    with pytest.raises(ValueError, match="left columns"):
        matrix_multiply([[1, 2]], [[3, 4]])


@pytest.mark.parametrize("operation", [matrix_add, matrix_multiply, matrix_transpose])
def test_matrix_operations_reject_ragged_rows(operation) -> None:
    if operation is matrix_add:
        args = ([[1, 2], [3]], [[1, 2], [3, 4]])
    elif operation is matrix_multiply:
        args = ([[1, 2], [3]], [[1], [2]])
    else:
        args = ([[1, 2], [3]],)
    with pytest.raises(ValueError, match="rectangular"):
        operation(*args)


def test_matrix_operations_reject_non_integer_values() -> None:
    with pytest.raises(TypeError, match="integers"):
        matrix_transpose([[1, 2.5]])


def test_matrix_operations_reject_empty_matrices() -> None:
    with pytest.raises(ValueError, match="non-empty"):
        matrix_transpose([])


def test_native_matrix_builtins_are_available_without_import(tmp_path, capsys) -> None:
    from pyinchant.runtime import execute_source

    source = (
        "print(matrix_add([[1, 2]], [[3, 4]]))\\n"
        "print(matrix_multiply([[1, 2]], [[3], [4]]))\\n"
        "print(matrix_transpose([[1, 2, 3], [4, 5, 6]]))\\n"
    )
    execute_source(source, str(tmp_path / "matrix_builtins.pyi"))
    assert capsys.readouterr().out.splitlines() == [
        "[[4, 6]]",
        "[[11]]",
        "[[1, 4], [2, 5], [3, 6]]",
    ]


def test_vector_mean_computes_arithmetic_mean() -> None:
    assert vector_mean([2, 4, 6, 8]) == 5.0


def test_vector_mean_accepts_generators() -> None:
    assert vector_mean(value for value in [1.5, 2.5, 3.5]) == 2.5


def test_vector_mean_rejects_empty_and_non_finite_values() -> None:
    with pytest.raises(ValueError, match="at least one"):
        vector_mean([])
    with pytest.raises(ValueError, match="finite"):
        vector_mean([1.0, float("nan")])


def test_vector_variance_uses_population_definition() -> None:
    assert vector_variance([2, 4, 4, 4, 5, 5, 7, 9]) == pytest.approx(4.0)


def test_vector_variance_handles_identical_values() -> None:
    assert vector_variance([3.25, 3.25, 3.25]) == 0.0


def test_statistics_builtins_are_available_without_import(tmp_path, capsys) -> None:
    from pyinchant.runtime import execute_source

    execute_source(
        "print(vector_mean([1, 2, 3, 4]))\\n"
        "print(vector_variance([2, 4, 4, 4, 5, 5, 7, 9]))\\n",
        str(tmp_path / "statistics.pyi"),
    )
    output = capsys.readouterr().out.splitlines()
    assert output[0] == "2.5"
    assert float(output[1]) == pytest.approx(4.0)


def test_matrix_determinant_one_by_one() -> None:
    assert matrix_determinant([[7]]) == 7


def test_matrix_determinant_two_by_two() -> None:
    assert matrix_determinant([[1, 2], [3, 4]]) == -2


def test_matrix_determinant_three_by_three() -> None:
    assert matrix_determinant([[6, 1, 1], [4, -2, 5], [2, 8, 7]]) == -306


def test_matrix_determinant_requires_square_matrix() -> None:
    with pytest.raises(ValueError, match="square"):
        matrix_determinant([[1, 2, 3], [4, 5, 6]])


def test_matrix_determinant_returns_zero_for_singular_matrix() -> None:
    assert matrix_determinant([[1, 2], [2, 4]]) == 0


def test_matrix_determinant_preserves_arbitrary_precision() -> None:
    huge = 2**100
    assert matrix_determinant([[huge, 0], [0, huge]]) == huge * huge


def test_matrix_determinant_handles_row_swaps() -> None:
    assert matrix_determinant([[0, 1], [2, 3]]) == -2


def test_matrix_determinant_is_available_without_import(tmp_path, capsys) -> None:
    from pyinchant.runtime import execute_source

    execute_source(
        "print(matrix_determinant([[1, 2], [3, 4]]))\\n",
        str(tmp_path / "determinant.pyi"),
    )
    assert capsys.readouterr().out.strip() == "-2"


def test_sum_reals_uses_compensated_precision():
    from pyinchant.runtime.native import sum_reals

    assert sum_reals([1e16, 1.0, -1e16]) == pytest.approx(1.0)


def test_dot_product_reals_computes_products():
    from pyinchant.runtime.native import dot_product_reals

    assert dot_product_reals([1.5, 2.0], [2.0, 3.0]) == pytest.approx(9.0)


def test_dot_product_reals_requires_equal_lengths():
    from pyinchant.runtime.native import dot_product_reals

    with pytest.raises(ValueError, match="equal lengths"):
        dot_product_reals([1.0], [1.0, 2.0])


def test_real_kernels_reject_boolean_and_non_finite_values():
    from pyinchant.runtime.native import dot_product_reals, sum_reals

    with pytest.raises(TypeError):
        sum_reals([True, 1.0])
    with pytest.raises(ValueError, match="finite"):
        dot_product_reals([1.0], [float("inf")])

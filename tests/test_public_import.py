import math

import pyinchant


def test_single_import_exposes_core_and_math_api():
    assert pyinchant.__version__
    assert pyinchant.gcd(84, 30) == 6
    assert pyinchant.mean([2, 4, 6]) == 4
    assert pyinchant.math.sqrt(144) == 12
    assert pyinchant.PI == math.pi


def test_single_import_exposes_grouped_modules():
    assert pyinchant.mathx.gcd(48, 18) == 6
    assert pyinchant.json.loads('{"ok": true}') == {"ok": True}
    document = pyinchant.pjson.loads(
        pyinchant.pjson.dumps({"answer": 42})
    )
    assert document["$data"] == {"answer": 42}


def test_single_import_exposes_native_facade():
    assert pyinchant.native.sum_ints([10, 20, 30]) == 60
    assert pyinchant.native.dot_product([1, 2], [3, 4]) == 11
    assert pyinchant.native.backend() in {"c++", "python"}
    assert isinstance(pyinchant.native.available(), bool)


def test_native_optimized_operations_are_available_at_package_level():
    assert pyinchant.sum_ints([1, 2, 3]) == 6
    assert pyinchant.matrix_add([[1, 2]], [[3, 4]]) == [[4, 6]]
    assert pyinchant.matrix_determinant([[1, 2], [3, 4]]) == -2
    assert pyinchant.matrix_multiply([[1, 2]], [[3], [4]]) == [[11]]
    assert pyinchant.matrix_transpose([[1, 2, 3]]) == [[1], [2], [3]]


def test_public_api_is_importable_with_one_statement():
    # The source itself contains exactly one import statement.
    source = (
        "import pyinchant\n"
        "print(pyinchant.gcd(84, 30))\n"
        "print(pyinchant.math.sqrt(81))\n"
        "print(pyinchant.pjson.loads(pyinchant.pjson.dumps({'x': 7}))['$data']['x'])\n"
    )
    namespace = {}
    exec(compile(source, "<one-import-example>", "exec"), namespace)
    assert namespace["pyinchant"].gcd(84, 30) == 6

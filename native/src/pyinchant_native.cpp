#define PY_SSIZE_T_CLEAN
#include <Python.h>

#include <cstdint>
#include <cmath>
#include <limits>
#include <utility>
#include <vector>

namespace {

using Matrix = std::vector<std::vector<std::int64_t>>;

bool read_int64_sequence(PyObject* object, std::vector<std::int64_t>& values) {
    PyObject* sequence = PySequence_Fast(object, "expected an iterable of integers");
    if (sequence == nullptr) return false;
    const Py_ssize_t size = PySequence_Fast_GET_SIZE(sequence);
    PyObject** items = PySequence_Fast_ITEMS(sequence);
    values.reserve(static_cast<std::size_t>(size));
    for (Py_ssize_t index = 0; index < size; ++index) {
        if (!PyLong_Check(items[index])) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_TypeError, "native numeric operations only accept integers");
            return false;
        }
        const long long value = PyLong_AsLongLong(items[index]);
        if (PyErr_Occurred()) {
            Py_DECREF(sequence);
            return false;
        }
        values.push_back(static_cast<std::int64_t>(value));
    }
    Py_DECREF(sequence);
    return true;
}

bool read_matrix(PyObject* object, Matrix& matrix, const char* name) {
    PyObject* rows = PySequence_Fast(object, "expected a matrix (iterable of rows)");
    if (rows == nullptr) return false;
    const Py_ssize_t row_count = PySequence_Fast_GET_SIZE(rows);
    if (row_count == 0) {
        Py_DECREF(rows);
        PyErr_Format(PyExc_ValueError, "%s must not be empty", name);
        return false;
    }
    PyObject** row_items = PySequence_Fast_ITEMS(rows);
    Py_ssize_t expected_columns = -1;
    matrix.reserve(static_cast<std::size_t>(row_count));
    for (Py_ssize_t row_index = 0; row_index < row_count; ++row_index) {
        std::vector<std::int64_t> row;
        if (!read_int64_sequence(row_items[row_index], row)) {
            Py_DECREF(rows);
            return false;
        }
        if (row.empty()) {
            Py_DECREF(rows);
            PyErr_Format(PyExc_ValueError, "%s rows must not be empty", name);
            return false;
        }
        if (expected_columns < 0) expected_columns = static_cast<Py_ssize_t>(row.size());
        if (static_cast<Py_ssize_t>(row.size()) != expected_columns) {
            Py_DECREF(rows);
            PyErr_Format(PyExc_ValueError, "%s must be rectangular", name);
            return false;
        }
        matrix.push_back(std::move(row));
    }
    Py_DECREF(rows);
    return true;
}

bool checked_add(std::int64_t left, std::int64_t right, std::int64_t& result) {
    const auto maximum = std::numeric_limits<std::int64_t>::max();
    const auto minimum = std::numeric_limits<std::int64_t>::min();
    if ((right > 0 && left > maximum - right) ||
        (right < 0 && left < minimum - right)) return false;
    result = left + right;
    return true;
}

bool checked_multiply(std::int64_t left, std::int64_t right, std::int64_t& result) {
    const auto maximum = std::numeric_limits<std::int64_t>::max();
    const auto minimum = std::numeric_limits<std::int64_t>::min();
    if (left == 0 || right == 0) { result = 0; return true; }
    if ((left == -1 && right == minimum) || (right == -1 && left == minimum)) return false;
    if (left > 0) {
        if ((right > 0 && left > maximum / right) ||
            (right < 0 && right < minimum / left)) return false;
    } else {
        if ((right > 0 && left < minimum / right) ||
            (right < 0 && left < maximum / right)) return false;
    }
    result = left * right;
    return true;
}

PyObject* matrix_to_python(const Matrix& matrix) {
    PyObject* outer = PyList_New(static_cast<Py_ssize_t>(matrix.size()));
    if (outer == nullptr) return nullptr;
    for (std::size_t row = 0; row < matrix.size(); ++row) {
        PyObject* inner = PyList_New(static_cast<Py_ssize_t>(matrix[row].size()));
        if (inner == nullptr) { Py_DECREF(outer); return nullptr; }
        for (std::size_t column = 0; column < matrix[row].size(); ++column) {
            PyObject* value = PyLong_FromLongLong(static_cast<long long>(matrix[row][column]));
            if (value == nullptr) { Py_DECREF(inner); Py_DECREF(outer); return nullptr; }
            PyList_SET_ITEM(inner, static_cast<Py_ssize_t>(column), value);
        }
        PyList_SET_ITEM(outer, static_cast<Py_ssize_t>(row), inner);
    }
    return outer;
}


bool read_real_sequence(PyObject* object, std::vector<double>& values) {
    PyObject* sequence = PySequence_Fast(object, "expected an iterable of real numbers");
    if (sequence == nullptr) return false;
    const Py_ssize_t size = PySequence_Fast_GET_SIZE(sequence);
    PyObject** items = PySequence_Fast_ITEMS(sequence);
    values.reserve(static_cast<std::size_t>(size));
    for (Py_ssize_t index = 0; index < size; ++index) {
        if (!PyLong_Check(items[index]) && !PyFloat_Check(items[index])) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_TypeError, "statistics operations only accept real numbers");
            return false;
        }
        const double value = PyFloat_AsDouble(items[index]);
        if (PyErr_Occurred()) {
            Py_DECREF(sequence);
            return false;
        }
        if (!std::isfinite(value)) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_ValueError, "statistics operations require finite numbers");
            return false;
        }
        values.push_back(value);
    }
    Py_DECREF(sequence);
    if (values.empty()) {
        PyErr_SetString(PyExc_ValueError, "statistics require at least one value");
        return false;
    }
    return true;
}

PyObject* native_sum_reals(PyObject*, PyObject* args) {
    PyObject* input = nullptr;
    if (!PyArg_ParseTuple(args, "O:sum_reals", &input)) return nullptr;
    std::vector<double> values;
    if (!read_real_sequence(input, values)) return nullptr;
    double total = 0.0;
    double compensation = 0.0;
    Py_BEGIN_ALLOW_THREADS
    // Neumaier compensation also handles large/small cancellation orders.
    for (const double value : values) {
        const double next = total + value;
        if (std::abs(total) >= std::abs(value))
            compensation += (total - next) + value;
        else
            compensation += (value - next) + total;
        total = next;
    }
    total += compensation;
    Py_END_ALLOW_THREADS
    if (!std::isfinite(total)) {
        PyErr_SetString(PyExc_OverflowError, "sum_reals result is outside the finite float range");
        return nullptr;
    }
    return PyFloat_FromDouble(total);
}

PyObject* native_dot_product_reals(PyObject*, PyObject* args) {
    PyObject *left_input = nullptr, *right_input = nullptr;
    if (!PyArg_ParseTuple(args, "OO:dot_product_reals", &left_input, &right_input)) return nullptr;
    std::vector<double> left, right;
    if (!read_real_sequence(left_input, left) || !read_real_sequence(right_input, right)) return nullptr;
    if (left.size() != right.size()) {
        PyErr_SetString(PyExc_ValueError, "dot_product_reals inputs must have equal lengths");
        return nullptr;
    }
    double total = 0.0;
    double compensation = 0.0;
    bool overflow = false;
    Py_BEGIN_ALLOW_THREADS
    for (std::size_t index = 0; index < left.size(); ++index) {
        const double product = left[index] * right[index];
        if (!std::isfinite(product)) { overflow = true; break; }
        const double next = total + product;
        if (std::abs(total) >= std::abs(product))
            compensation += (total - next) + product;
        else
            compensation += (product - next) + total;
        total = next;
    }
    total += compensation;
    Py_END_ALLOW_THREADS
    if (overflow || !std::isfinite(total)) {
        PyErr_SetString(PyExc_OverflowError, "dot_product_reals result is outside the finite float range");
        return nullptr;
    }
    return PyFloat_FromDouble(total);
}

PyObject* native_vector_mean(PyObject*, PyObject* args) {
    PyObject* input = nullptr;
    if (!PyArg_ParseTuple(args, "O:vector_mean", &input)) return nullptr;
    std::vector<double> values;
    if (!read_real_sequence(input, values)) return nullptr;
    double mean = 0.0;
    Py_BEGIN_ALLOW_THREADS
    double total = 0.0;
    for (const double value : values) total += value;
    mean = total / static_cast<double>(values.size());
    Py_END_ALLOW_THREADS
    if (!std::isfinite(mean)) {
        PyErr_SetString(PyExc_OverflowError, "vector_mean result is outside the finite float range");
        return nullptr;
    }
    return PyFloat_FromDouble(mean);
}

PyObject* native_vector_variance(PyObject*, PyObject* args) {
    PyObject* input = nullptr;
    if (!PyArg_ParseTuple(args, "O:vector_variance", &input)) return nullptr;
    std::vector<double> values;
    if (!read_real_sequence(input, values)) return nullptr;
    double mean = 0.0;
    double squared_deviations = 0.0;
    Py_BEGIN_ALLOW_THREADS
    // Welford's online algorithm computes population variance in one pass.
    std::size_t count = 0;
    double running_mean = 0.0;
    double sum_squares = 0.0;
    for (const double value : values) {
        ++count;
        const double delta = value - running_mean;
        running_mean += delta / static_cast<double>(count);
        const double delta_after = value - running_mean;
        sum_squares += delta * delta_after;
    }
    mean = running_mean;
    squared_deviations = sum_squares / static_cast<double>(count);
    Py_END_ALLOW_THREADS
    if (!std::isfinite(mean) || !std::isfinite(squared_deviations)) {
        PyErr_SetString(PyExc_OverflowError, "vector_variance result is outside the finite float range");
        return nullptr;
    }
    return PyFloat_FromDouble(squared_deviations);
}

PyObject* native_sum_ints(PyObject*, PyObject* args) {
    PyObject* input = nullptr;
    if (!PyArg_ParseTuple(args, "O:sum_ints", &input)) return nullptr;
    std::vector<std::int64_t> values;
    if (!read_int64_sequence(input, values)) return nullptr;
    std::int64_t total = 0;
    bool overflow = false;
    Py_BEGIN_ALLOW_THREADS
    for (const auto value : values) {
        std::int64_t next = 0;
        if (!checked_add(total, value, next)) { overflow = true; break; }
        total = next;
    }
    Py_END_ALLOW_THREADS
    if (overflow) { PyErr_SetString(PyExc_OverflowError, "native integer sum exceeds int64 range"); return nullptr; }
    return PyLong_FromLongLong(static_cast<long long>(total));
}

PyObject* native_dot_product(PyObject*, PyObject* args) {
    PyObject *left_input = nullptr, *right_input = nullptr;
    if (!PyArg_ParseTuple(args, "OO:dot_product", &left_input, &right_input)) return nullptr;
    std::vector<std::int64_t> left, right;
    if (!read_int64_sequence(left_input, left) || !read_int64_sequence(right_input, right)) return nullptr;
    if (left.size() != right.size()) {
        PyErr_SetString(PyExc_ValueError, "dot_product inputs must have equal lengths");
        return nullptr;
    }
    std::int64_t total = 0;
    bool overflow = false;
    Py_BEGIN_ALLOW_THREADS
    for (std::size_t index = 0; index < left.size(); ++index) {
        std::int64_t product = 0, next = 0;
        if (!checked_multiply(left[index], right[index], product) ||
            !checked_add(total, product, next)) { overflow = true; break; }
        total = next;
    }
    Py_END_ALLOW_THREADS
    if (overflow) { PyErr_SetString(PyExc_OverflowError, "native dot product exceeds int64 range"); return nullptr; }
    return PyLong_FromLongLong(static_cast<long long>(total));
}


bool checked_subtract(std::int64_t left, std::int64_t right, std::int64_t& result) {
    const auto maximum = std::numeric_limits<std::int64_t>::max();
    const auto minimum = std::numeric_limits<std::int64_t>::min();
    if ((right > 0 && left < minimum + right) ||
        (right < 0 && left > maximum + right)) return false;
    result = left - right;
    return true;
}

PyObject* native_matrix_determinant(PyObject*, PyObject* args) {
    PyObject* input = nullptr;
    if (!PyArg_ParseTuple(args, "O:matrix_determinant", &input)) return nullptr;
    Matrix values;
    if (!read_matrix(input, values, "matrix")) return nullptr;
    const std::size_t size = values.size();
    if (values[0].size() != size) {
        PyErr_SetString(PyExc_ValueError, "matrix_determinant requires a square matrix");
        return nullptr;
    }
    if (size == 1) return PyLong_FromLongLong(static_cast<long long>(values[0][0]));

    std::int64_t previous_pivot = 1;
    int sign = 1;
    bool overflow = false;
    bool singular = false;
    Py_BEGIN_ALLOW_THREADS
    for (std::size_t pivot_index = 0; pivot_index + 1 < size; ++pivot_index) {
        std::size_t pivot_row = pivot_index;
        while (pivot_row < size && values[pivot_row][pivot_index] == 0) ++pivot_row;
        if (pivot_row == size) {
            singular = true;
            break;
        }
        if (pivot_row != pivot_index) {
            std::swap(values[pivot_row], values[pivot_index]);
            sign = -sign;
        }
        const std::int64_t pivot = values[pivot_index][pivot_index];
        for (std::size_t row = pivot_index + 1; row < size && !overflow; ++row) {
            for (std::size_t column = pivot_index + 1; column < size; ++column) {
                std::int64_t first = 0, second = 0, numerator = 0;
                if (!checked_multiply(values[row][column], pivot, first) ||
                    !checked_multiply(values[row][pivot_index], values[pivot_index][column], second) ||
                    !checked_subtract(first, second, numerator)) {
                    overflow = true;
                    break;
                }
                if (numerator % previous_pivot != 0) {
                    overflow = true;
                    break;
                }
                values[row][column] = numerator / previous_pivot;
            }
        }
        for (std::size_t row = pivot_index + 1; row < size; ++row)
            values[row][pivot_index] = 0;
        previous_pivot = pivot;
        if (overflow) break;
    }
    Py_END_ALLOW_THREADS
    if (overflow) {
        PyErr_SetString(PyExc_OverflowError, "native matrix determinant exceeds int64 intermediate range");
        return nullptr;
    }
    if (singular) return PyLong_FromLong(0);
    const std::int64_t determinant = values[size - 1][size - 1];
    if (sign < 0) {
        if (determinant == std::numeric_limits<std::int64_t>::min()) {
            PyErr_SetString(PyExc_OverflowError, "native matrix determinant exceeds int64 range");
            return nullptr;
        }
        return PyLong_FromLongLong(static_cast<long long>(-determinant));
    }
    return PyLong_FromLongLong(static_cast<long long>(determinant));
}

PyObject* native_matrix_add(PyObject*, PyObject* args) {
    PyObject *left_input = nullptr, *right_input = nullptr;
    if (!PyArg_ParseTuple(args, "OO:matrix_add", &left_input, &right_input)) return nullptr;
    Matrix left, right;
    if (!read_matrix(left_input, left, "left matrix") ||
        !read_matrix(right_input, right, "right matrix")) return nullptr;
    if (left.size() != right.size() || left[0].size() != right[0].size()) {
        PyErr_SetString(PyExc_ValueError, "matrix_add requires matrices with identical shapes");
        return nullptr;
    }
    Matrix result(left.size(), std::vector<std::int64_t>(left[0].size()));
    bool overflow = false;
    Py_BEGIN_ALLOW_THREADS
    for (std::size_t r = 0; r < left.size() && !overflow; ++r)
        for (std::size_t c = 0; c < left[r].size(); ++c)
            if (!checked_add(left[r][c], right[r][c], result[r][c])) { overflow = true; break; }
    Py_END_ALLOW_THREADS
    if (overflow) { PyErr_SetString(PyExc_OverflowError, "matrix_add exceeds int64 range"); return nullptr; }
    return matrix_to_python(result);
}

PyObject* native_matrix_transpose(PyObject*, PyObject* args) {
    PyObject* input = nullptr;
    if (!PyArg_ParseTuple(args, "O:matrix_transpose", &input)) return nullptr;
    Matrix source;
    if (!read_matrix(input, source, "matrix")) return nullptr;
    Matrix result(source[0].size(), std::vector<std::int64_t>(source.size()));
    Py_BEGIN_ALLOW_THREADS
    for (std::size_t r = 0; r < source.size(); ++r)
        for (std::size_t c = 0; c < source[r].size(); ++c) result[c][r] = source[r][c];
    Py_END_ALLOW_THREADS
    return matrix_to_python(result);
}

PyObject* native_matrix_multiply(PyObject*, PyObject* args) {
    PyObject *left_input = nullptr, *right_input = nullptr;
    if (!PyArg_ParseTuple(args, "OO:matrix_multiply", &left_input, &right_input)) return nullptr;
    Matrix left, right;
    if (!read_matrix(left_input, left, "left matrix") ||
        !read_matrix(right_input, right, "right matrix")) return nullptr;
    if (left[0].size() != right.size()) {
        PyErr_SetString(PyExc_ValueError, "matrix_multiply requires left columns to equal right rows");
        return nullptr;
    }
    Matrix result(left.size(), std::vector<std::int64_t>(right[0].size(), 0));
    bool overflow = false;
    Py_BEGIN_ALLOW_THREADS
    for (std::size_t r = 0; r < left.size() && !overflow; ++r) {
        for (std::size_t c = 0; c < right[0].size() && !overflow; ++c) {
            std::int64_t total = 0;
            for (std::size_t k = 0; k < right.size(); ++k) {
                std::int64_t product = 0, next = 0;
                if (!checked_multiply(left[r][k], right[k][c], product) ||
                    !checked_add(total, product, next)) { overflow = true; break; }
                total = next;
            }
            result[r][c] = total;
        }
    }
    Py_END_ALLOW_THREADS
    if (overflow) { PyErr_SetString(PyExc_OverflowError, "matrix_multiply exceeds int64 range"); return nullptr; }
    return matrix_to_python(result);
}


PyObject* native_gcd_ints(PyObject*, PyObject* args) {
    long long left = 0, right = 0;
    if (!PyArg_ParseTuple(args, "LL:gcd_ints", &left, &right)) return nullptr;
    auto magnitude = [](long long value) -> std::uint64_t {
        return value < 0
            ? static_cast<std::uint64_t>(-(value + 1)) + 1
            : static_cast<std::uint64_t>(value);
    };
    std::uint64_t a = magnitude(left), b = magnitude(right);
    while (b != 0) {
        const std::uint64_t remainder = a % b;
        a = b;
        b = remainder;
    }
    return PyLong_FromUnsignedLongLong(static_cast<unsigned long long>(a));
}

PyObject* native_is_prime(PyObject*, PyObject* args) {
    long long input = 0;
    if (!PyArg_ParseTuple(args, "L:is_prime", &input)) return nullptr;
    if (input < 2) Py_RETURN_FALSE;
    const std::uint64_t n = static_cast<std::uint64_t>(input);
    if (n == 2 || n == 3) Py_RETURN_TRUE;
    if (n % 2 == 0 || n % 3 == 0) Py_RETURN_FALSE;
    bool prime = true;
    Py_BEGIN_ALLOW_THREADS
    for (std::uint64_t divisor = 5; divisor <= n / divisor; divisor += 6) {
        if (n % divisor == 0 || n % (divisor + 2) == 0) {
            prime = false;
            break;
        }
    }
    Py_END_ALLOW_THREADS
    if (prime) Py_RETURN_TRUE;
    Py_RETURN_FALSE;
}

PyMethodDef methods[] = {
    {"gcd_ints", native_gcd_ints, METH_VARARGS, "Compute the greatest common divisor of two int64 values."},
    {"is_prime", native_is_prime, METH_VARARGS, "Test primality for a signed int64 value."},
    {"sum_reals", native_sum_reals, METH_VARARGS, "Sum finite real values using compensated C++ arithmetic."},
    {"dot_product_reals", native_dot_product_reals, METH_VARARGS, "Compute a compensated real-vector dot product."},
    {"vector_mean", native_vector_mean, METH_VARARGS, "Compute the arithmetic mean of real values."},
    {"vector_variance", native_vector_variance, METH_VARARGS, "Compute population variance using Welford’s algorithm."},
    {"sum_ints", native_sum_ints, METH_VARARGS, "Sum integers using the native C++ engine."},
    {"dot_product", native_dot_product, METH_VARARGS, "Compute an integer vector dot product."},
    {"matrix_determinant", native_matrix_determinant, METH_VARARGS, "Compute an exact integer matrix determinant."},
    {"matrix_add", native_matrix_add, METH_VARARGS, "Add two integer matrices."},
    {"matrix_multiply", native_matrix_multiply, METH_VARARGS, "Multiply two integer matrices."},
    {"matrix_transpose", native_matrix_transpose, METH_VARARGS, "Transpose an integer matrix."},
    {nullptr, nullptr, 0, nullptr},
};

PyModuleDef module = {
    PyModuleDef_HEAD_INIT, "_native",
    "Optional C++ acceleration module for PyInchant.", -1, methods,
};

}  // namespace

PyMODINIT_FUNC PyInit__native() { return PyModule_Create(&module); }

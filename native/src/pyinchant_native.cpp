#define PY_SSIZE_T_CLEAN
#include <Python.h>

#include <cstdint>
#include <limits>
#include <vector>

namespace {

bool read_int64_sequence(PyObject* object, std::vector<std::int64_t>& values) {
    PyObject* sequence = PySequence_Fast(
        object,
        "expected an iterable of integers"
    );
    if (sequence == nullptr) {
        return false;
    }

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

bool checked_add(std::int64_t left, std::int64_t right, std::int64_t& result) {
    const auto maximum = std::numeric_limits<std::int64_t>::max();
    const auto minimum = std::numeric_limits<std::int64_t>::min();

    if ((right > 0 && left > maximum - right) ||
        (right < 0 && left < minimum - right)) {
        return false;
    }
    result = left + right;
    return true;
}

bool checked_multiply(std::int64_t left, std::int64_t right, std::int64_t& result) {
    const auto maximum = std::numeric_limits<std::int64_t>::max();
    const auto minimum = std::numeric_limits<std::int64_t>::min();

    if (left == 0 || right == 0) {
        result = 0;
        return true;
    }
    if ((left == -1 && right == minimum) ||
        (right == -1 && left == minimum)) {
        return false;
    }
    if (left > 0) {
        if ((right > 0 && left > maximum / right) ||
            (right < 0 && right < minimum / left)) {
            return false;
        }
    } else {
        if ((right > 0 && left < minimum / right) ||
            (right < 0 && left < maximum / right)) {
            return false;
        }
    }
    result = left * right;
    return true;
}

PyObject* native_sum_ints(PyObject*, PyObject* args) {
    PyObject* input = nullptr;
    if (!PyArg_ParseTuple(args, "O:sum_ints", &input)) {
        return nullptr;
    }

    std::vector<std::int64_t> values;
    if (!read_int64_sequence(input, values)) {
        return nullptr;
    }

    std::int64_t total = 0;
    bool overflow = false;
    Py_BEGIN_ALLOW_THREADS
    for (const auto value : values) {
        std::int64_t next = 0;
        if (!checked_add(total, value, next)) {
            overflow = true;
            break;
        }
        total = next;
    }
    Py_END_ALLOW_THREADS

    if (overflow) {
        PyErr_SetString(PyExc_OverflowError, "native integer sum exceeds int64 range");
        return nullptr;
    }
    return PyLong_FromLongLong(static_cast<long long>(total));
}

PyObject* native_dot_product(PyObject*, PyObject* args) {
    PyObject* left_input = nullptr;
    PyObject* right_input = nullptr;
    if (!PyArg_ParseTuple(args, "OO:dot_product", &left_input, &right_input)) {
        return nullptr;
    }

    std::vector<std::int64_t> left;
    std::vector<std::int64_t> right;
    if (!read_int64_sequence(left_input, left) ||
        !read_int64_sequence(right_input, right)) {
        return nullptr;
    }

    if (left.size() != right.size()) {
        PyErr_SetString(PyExc_ValueError, "dot_product inputs must have equal lengths");
        return nullptr;
    }

    std::int64_t total = 0;
    bool overflow = false;
    Py_BEGIN_ALLOW_THREADS
    for (std::size_t index = 0; index < left.size(); ++index) {
        std::int64_t product = 0;
        std::int64_t next = 0;
        if (!checked_multiply(left[index], right[index], product) ||
            !checked_add(total, product, next)) {
            overflow = true;
            break;
        }
        total = next;
    }
    Py_END_ALLOW_THREADS

    if (overflow) {
        PyErr_SetString(PyExc_OverflowError, "native dot product exceeds int64 range");
        return nullptr;
    }
    return PyLong_FromLongLong(static_cast<long long>(total));
}

PyMethodDef methods[] = {
    {"sum_ints", native_sum_ints, METH_VARARGS,
     "Sum an iterable of integers using the native C++ engine."},
    {"dot_product", native_dot_product, METH_VARARGS,
     "Compute the integer dot product of two equal-length iterables."},
    {nullptr, nullptr, 0, nullptr},
};

PyModuleDef module = {
    PyModuleDef_HEAD_INIT,
    "_native",
    "Optional C++ acceleration module for PyInchant.",
    -1,
    methods,
};

}  // namespace

PyMODINIT_FUNC PyInit__native() {
    return PyModule_Create(&module);
}

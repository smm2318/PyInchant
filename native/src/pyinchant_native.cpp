#define PY_SSIZE_T_CLEAN
#include <Python.h>

#include <limits>
#include <vector>

namespace {

PyObject* native_sum_ints(PyObject*, PyObject* args) {
    PyObject* values_object = nullptr;
    if (!PyArg_ParseTuple(args, "O:sum_ints", &values_object)) {
        return nullptr;
    }

    PyObject* sequence = PySequence_Fast(
        values_object,
        "sum_ints expects an iterable of integers"
    );
    if (sequence == nullptr) {
        return nullptr;
    }

    const Py_ssize_t size = PySequence_Fast_GET_SIZE(sequence);
    PyObject** items = PySequence_Fast_ITEMS(sequence);
    long long total = 0;

    for (Py_ssize_t index = 0; index < size; ++index) {
        if (!PyLong_Check(items[index])) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_TypeError, "sum_ints only accepts integers");
            return nullptr;
        }

        const long long value = PyLong_AsLongLong(items[index]);
        if (PyErr_Occurred()) {
            Py_DECREF(sequence);
            return nullptr;
        }

        if ((value > 0 && total > std::numeric_limits<long long>::max() - value) ||
            (value < 0 && total < std::numeric_limits<long long>::min() - value)) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_OverflowError, "native integer sum exceeds int64 range");
            return nullptr;
        }
        total += value;
    }

    Py_DECREF(sequence);
    return PyLong_FromLongLong(total);
}

PyMethodDef methods[] = {
    {"sum_ints", native_sum_ints, METH_VARARGS,
     "Sum an iterable of integers using the native C++ engine."},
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

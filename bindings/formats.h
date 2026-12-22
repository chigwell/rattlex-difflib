/* Fast marshalling for the Rattlex formatters. All referenced immutable
   objects stay alive for the call. No Python object crosses the FFI. */
extern uint32_t rx_diff_line_junk(const uint8_t *, size_t);
extern uint32_t rx_diff_restore(uint32_t, uint32_t, uint32_t);

static PyObject *line_junk(PyObject *self, PyObject *line) {
    if (!PyUnicode_Check(line))
        return PyErr_Format(PyExc_TypeError, "expected a Unicode line");
    if (PyUnicode_KIND(line) == PyUnicode_1BYTE_KIND)
        return PyBool_FromLong(rx_diff_line_junk(PyUnicode_1BYTE_DATA(line),
                                                  PyUnicode_GET_LENGTH(line)));
    Words value = {0};
    if (convert(line, &value) < 0) return NULL;
    uint32_t params[5] = {0}, result = 0;
    rx_diff_run(12, PASS(value), NULL,0, NULL,0, NULL,0, params,5, &result,1);
    PyMem_Free(value.data);
    return PyBool_FromLong(result);
}

/* Keep the original line and its prefix out of the general word protocol.
   The Python generator requests exactly one element at a time. */
static PyObject *restore_one(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    if (nargs != 2) return PyErr_Format(PyExc_TypeError, "expected line and side");
    PyObject *line = args[0];
    unsigned long side = PyLong_AsUnsignedLong(args[1]);
    if (PyErr_Occurred()) return NULL;
    if (!PyUnicode_CheckExact(line)) Py_RETURN_NOTIMPLEMENTED;
    Py_ssize_t n = PyUnicode_GET_LENGTH(line);
    if (n < 2) Py_RETURN_NONE;
    int kind = PyUnicode_KIND(line);
    void *data = PyUnicode_DATA(line);
    if (!rx_diff_restore(PyUnicode_READ(kind, data, 0),
                         PyUnicode_READ(kind, data, 1), (uint32_t)side))
        Py_RETURN_NONE;
    return PyUnicode_Substring(line, 2, n);
}

static PyObject *bytes_only(PyObject *self, PyObject *seq) {
    if (!PyTuple_CheckExact(seq)) Py_RETURN_FALSE;
    for (Py_ssize_t i=0; i<PyTuple_GET_SIZE(seq); ++i)
        if (!PyBytes_CheckExact(PyTuple_GET_ITEM(seq,i))) Py_RETURN_FALSE;
    Py_RETURN_TRUE;
}

/* Return normalized lines or a complete table without constructing Python
   integers for every character in both input and output. The size estimate
   avoids re-rendering typical tables. Wrapped rows may require a retry. */
static PyObject *format_lines(PyObject *self, PyObject *args) {
    PyObject *seq, *headers, *params, *result = NULL;
    if (!PyArg_ParseTuple(args, "O!OO", &PyTuple_Type, &seq, &headers, &params))
        return NULL;
    int html = headers != Py_None;
    Words input = {0}, head = {0}, options = {0};
    uint32_t *out = NULL;
    if (lines(seq,&input)<0 || (html && convert(headers,&head)<0)
        || convert(params,&options)<0) goto done;
    size_t cap = input.n + 16;
    if (html) cap += 4096 + 384 * (size_t)PyTuple_GET_SIZE(seq) + 2 * input.n + head.n;
    for (;;) {
        if (cap > PY_SSIZE_T_MAX / sizeof(uint32_t)) {
            PyErr_NoMemory();
            goto done;
        }
        out = PyMem_New(uint32_t, cap);
        if (!out) { PyErr_NoMemory(); goto done; }
        size_t n;
        Py_BEGIN_ALLOW_THREADS
        n = rx_diff_run(html ? 19 : 17, PASS(input), PASS(head), NULL,0, NULL,0,
                        PASS(options), out, cap);
        Py_END_ALLOW_THREADS
        if (n <= cap) {
            result = html ? PyUnicode_FromKindAndData(PyUnicode_4BYTE_KIND, out, n)
                          : unpack_lines(out, n);
            break;
        }
        PyMem_Free(out);
        out = NULL;
        cap = n;
    }
done:
    PyMem_Free(input.data);
    PyMem_Free(head.data);
    PyMem_Free(options.data);
    PyMem_Free(out);
    return result;
}

#define RX_FORMAT_METHODS \
    {"line_junk",line_junk,METH_O,NULL}, \
    {"restore_one",(PyCFunction)(void(*)(void))restore_one,METH_FASTCALL,NULL}, \
    {"bytes_only",bytes_only,METH_O,NULL}, \
    {"format_lines",format_lines,METH_VARARGS,NULL},

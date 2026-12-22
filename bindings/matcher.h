/* Python object conversion for the Rattlex sequence matcher. Mutable
   inputs are snapshotted before borrowing references on free-threaded
   builds. No pointers to CPython objects are passed to native code. */
extern uint32_t rx_diff_views(const uint32_t *, size_t, uint32_t, uint32_t *, size_t);

static PyObject *dense_tuple(PyObject *self, PyObject *seq) {
    if (!PyList_CheckExact(seq) && !PyTuple_CheckExact(seq)) Py_RETURN_NONE;
    PyObject *items = PySequence_Tuple(seq);
    if (!items) return NULL;
    const Py_ssize_t n = PyTuple_GET_SIZE(items);
    size_t limit = n < 128 ? 256 : 2*(size_t)n;
    for (Py_ssize_t i=0; i<n; i++) {
        PyObject *x = PyTuple_GET_ITEM(items,i);
        if (!PyLong_CheckExact(x)) goto fallback;
        unsigned long id = token_value(x);
        if (id == (unsigned long)-1 && PyErr_Occurred()) {
            if (!PyErr_ExceptionMatches(PyExc_OverflowError)) { Py_DECREF(items); return NULL; }
            PyErr_Clear();
            goto fallback;
        }
        if (id >= limit || id >= UINT32_MAX) goto fallback;
    }
    return items;
fallback:
    Py_DECREF(items);
    Py_RETURN_NONE;
}

static PyObject *index_views(PyObject *self, PyObject *args) {
    PyObject *tokens, *keys, *pos = NULL, *popular = NULL, *empty = NULL, *result = NULL;
    int filter;
    Words b = {0};
    uint32_t *links = NULL;
    if (!PyArg_ParseTuple(args, "OOi", &tokens, &keys, &filter)) return NULL;
    if (!PyTuple_CheckExact(keys)) return PyErr_Format(PyExc_TypeError,"expected tuple of keys");
    if (convert(tokens,&b)<0) goto done;
    size_t n = b.n;
    size_t words = 2*n + (n < 128 ? 256 : 2*n);
    links = PyMem_Calloc(words,sizeof(*links));
    if (!links) { PyErr_NoMemory(); goto done; }
    uint32_t rows = rx_diff_views(PASS(b),filter,links,words);
    if (!rows) {
        PyErr_SetString(PyExc_ValueError,"invalid dense token array");
        goto done;
    }
    pos = _PyDict_NewPresized(rows-1);
    if (!pos) goto done;
    empty = PySet_New(NULL);
    if (!empty) goto done;
    popular = PySet_New(NULL);
    if (!popular) goto done;
    for (size_t i=0; i<n; i++) {
        size_t length = links[i];
        if (length == 0) continue;
        if (i >= (size_t)PyTuple_GET_SIZE(keys)) goto invalid;
        PyObject *key = PyTuple_GET_ITEM(keys,i);
        if (length == 1) {
            if (PySet_Add(popular,key) < 0) goto done;
            continue;
        }
        if (--length > n) goto invalid;
        PyObject *row = PyList_New(length);
        if (!row) goto done;
        size_t j = i;
        for (size_t k=0; k<length; k++) {
            if (j>=n) { Py_DECREF(row); goto invalid; }
            PyObject *at = PyLong_FromSize_t(j);
            if (!at) { Py_DECREF(row); goto done; }
            PyList_SET_ITEM(row,k,at);
            j = links[n+j];
        }
        int rc = PyDict_SetItem(pos,key,row);
        Py_DECREF(row);
        if (rc < 0) goto done;
    }
    result = PyTuple_Pack(3,pos,empty,popular);
    goto done;
invalid:
    PyErr_SetString(PyExc_ValueError, "invalid native index view");
done:
    PyMem_Free(b.data);
    PyMem_Free(links);
    Py_XDECREF(pos);
    Py_XDECREF(empty);
    Py_XDECREF(popular);
    return result;
}

static PyObject *length_score(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    if (nargs != 2) return PyErr_Format(PyExc_TypeError,"expected two sequences");
    Py_ssize_t n = PyObject_Length(args[0]);
    if (n < 0) return NULL;
    Py_ssize_t m = PyObject_Length(args[1]);
    if (m < 0) return NULL;
    return PyFloat_FromDouble(rx_diff_score(NULL,0,n,m,2));
}

/* Read sizes on every call. Users may edit the public list returned by
   get_matching_blocks(), so a cached scalar could return an obsolete score. */
static PyObject *block_score(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    if (nargs != 3) return PyErr_Format(PyExc_TypeError,"expected blocks and two sequences");
    PyObject *items = args[0];
    Py_ssize_t n = PyObject_Length(args[1]);
    if (n < 0) return NULL;
    Py_ssize_t m = PyObject_Length(args[2]);
    if (m < 0) return NULL;
    uint32_t local[256], *sizes=local;
    PyObject *result = NULL;
    PyObject *owned = NULL;
    if (!PyList_CheckExact(items)) Py_RETURN_NONE;
#ifdef Py_GIL_DISABLED
    owned = PyList_AsTuple(items);
    if (!owned) return NULL;
    items = owned;
#endif
    Py_ssize_t count = PySequence_Fast_GET_SIZE(items);
    if (count > 256) {
        sizes = PyMem_New(uint32_t,count);
        if (!sizes) { Py_XDECREF(owned); return PyErr_NoMemory(); }
    }
    for (Py_ssize_t i=0; i<count; i++) {
        PyObject *triple = PySequence_Fast_GET_ITEM(items,i);
        if (!PyTuple_Check(triple) || PyTuple_GET_SIZE(triple)!=3) goto fallback;
        PyObject *size = PyTuple_GET_ITEM(triple,2);
        if (!PyLong_CheckExact(size)) goto fallback;
        unsigned long value=token_value(size);
        if (value > UINT32_MAX) { PyErr_Clear(); goto fallback; }
        sizes[i] = (uint32_t)value;
    }
    result = PyFloat_FromDouble(rx_diff_score(sizes,count,n,m,3));
    goto done;
fallback:
    result=Py_NewRef(Py_None);
done:
    if (sizes!=local) PyMem_Free(sizes);
    Py_XDECREF(owned);
    return result;
}

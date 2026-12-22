#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <stdint.h>

/* Rattlex slices use pointer, length. Every owned array is private to
   this call, including on free-threaded CPython. */
typedef struct { uint32_t *data; size_t n; } Words;
extern size_t rx_diff_run(uint32_t, const uint32_t *, size_t,
    const uint32_t *, size_t, const uint32_t *, size_t,
    const uint32_t *, size_t, const uint32_t *, size_t, uint32_t *, size_t);
extern double rx_diff_score(const uint32_t *, size_t, size_t, size_t, uint32_t);
#define PASS(v) (v).data, (v).n

/* CPython 3.13-3.15 expose inline access for small exact integers.
   Negative and noncompact values retain the checked conversion path. */
static inline unsigned long token_value(PyObject *v) {
#ifdef PyUnstable_Long_IsCompact
    if (PyLong_CheckExact(v) && PyUnstable_Long_IsCompact((PyLongObject *)v)) {
        Py_ssize_t x = PyUnstable_Long_CompactValue((PyLongObject *)v);
        if (x >= 0) return (unsigned long)x;
    }
#endif
    return PyLong_AsUnsignedLong(v);
}

static int convert(PyObject *o, Words *v) {
    PyObject *seq = NULL;
    Py_ssize_t n;
    if (PyUnicode_Check(o)) n = PyUnicode_GET_LENGTH(o);
    else if (PyBytes_Check(o)) n = PyBytes_GET_SIZE(o);
    else {
        seq = PySequence_Tuple(o);
        if (!seq) return -1;
        n = PyTuple_GET_SIZE(seq);
    }
    if (n > UINT32_MAX) {
        Py_XDECREF(seq);
        PyErr_SetString(PyExc_OverflowError, "token limit exceeded");
        return -1;
    }
    v->n = (size_t)n;
    if (!n) { Py_XDECREF(seq); return 0; }
    v->data = PyMem_New(uint32_t, n);
    if (!v->data) { Py_XDECREF(seq); PyErr_NoMemory(); return -1; }
    if (seq) {
        for (Py_ssize_t i=0; i<n; i++) {
            unsigned long x = token_value(PyTuple_GET_ITEM(seq,i));
            if (x > UINT32_MAX) {
                Py_DECREF(seq);
                if (!PyErr_Occurred())
                    PyErr_SetString(PyExc_OverflowError, "token outside uint32");
                return -1;
            }
            v->data[i] = (uint32_t)x;
        }
        Py_DECREF(seq);
    } else if (PyBytes_Check(o)) {
        const unsigned char *s = (const unsigned char *)PyBytes_AS_STRING(o);
        for (Py_ssize_t i=0; i<n; i++) v->data[i] = s[i];
    } else {
        const int kind = PyUnicode_KIND(o);
        void *s = PyUnicode_DATA(o);
        for (Py_ssize_t i=0; i<n; i++) v->data[i] = PyUnicode_READ(kind,s,i);
    }
    return 0;
}

/* Convert a frozen tuple of exact strings straight to the Rattlex line
   layout. Keep the snapshot alive until the copy completes. */
static int lines(PyObject *seq, Words *v) {
    Py_ssize_t n = PyTuple_GET_SIZE(seq);
    size_t total = n;
    if ((size_t)n > UINT32_MAX) goto overflow;
    for (Py_ssize_t i=0; i<n; i++) {
        PyObject *item = PyTuple_GET_ITEM(seq,i);
        if (!PyUnicode_CheckExact(item)) {
            PyErr_SetString(PyExc_TypeError, "expected exact strings");
            return -1;
        }
        size_t size = PyUnicode_GET_LENGTH(item);
        if (size > UINT32_MAX - total) goto overflow;
        total += size;
    }
    v->n = total;
    if (!total) return 0;
    v->data = PyMem_New(uint32_t, total);
    if (!v->data) { PyErr_NoMemory(); return -1; }
    uint32_t *dest = v->data;
    for (Py_ssize_t i=0; i<n; i++) {
        PyObject *item = PyTuple_GET_ITEM(seq,i);
        Py_ssize_t len = PyUnicode_GET_LENGTH(item);
        *dest++ = (uint32_t)len;
        int kind = PyUnicode_KIND(item);
        void *data = PyUnicode_DATA(item);
        for (Py_ssize_t j=0; j<len; j++) *dest++ = PyUnicode_READ(kind,data,j);
    }
    return 0;
overflow:
    PyErr_SetString(PyExc_OverflowError,"packed lines exceed the uint32 limit");
    return -1;
}

static PyObject *unpack_lines(const uint32_t *data, size_t n) {
    PyObject *result = PyList_New(0);
    if (!result) return NULL;
    for (size_t cursor=0; cursor<n;) {
        size_t len = data[cursor++];
        if (len > n - cursor) {
            PyErr_SetString(PyExc_ValueError,"incomplete native line");
            Py_DECREF(result);
            return NULL;
        }
        PyObject *line = PyUnicode_FromKindAndData(PyUnicode_4BYTE_KIND,data+cursor,len);
        if (!line || PyList_Append(result,line)<0) {
            Py_XDECREF(line);
            Py_DECREF(result);
            return NULL;
        }
        Py_DECREF(line);
        cursor += len;
    }
    return result;
}

static PyObject *run(PyObject *self, PyObject *args) {
    unsigned int op;
    PyObject *input[5], *result=NULL;
    Words v[5] = {{0}};
    uint32_t *out=NULL;
    if (!PyArg_ParseTuple(args, "IOOOOO", &op, &input[0], &input[1],
                         &input[2], &input[3], &input[4])) return NULL;
    int delta = op == 16 && PyTuple_CheckExact(input[1]) && PyTuple_CheckExact(input[2]);
    for (int i=0; i<5; i++) {
        int packed = (op == 7 && i == 1 && PyTuple_CheckExact(input[i]))
                     || (delta && (i == 1 || i == 2));
        if ((packed ? lines : convert)(input[i], &v[i]) < 0) goto done;
    }
    size_t cap = op==0 || op==3 ? 3 : 64;
    // Avoid a second diff when the output is larger than 64 words.
    if (delta) cap += v[1].n + v[2].n + 2*(PyTuple_GET_SIZE(input[1])+PyTuple_GET_SIZE(input[2]));
    if (op == 19) cap += 2048 + 3*v[0].n;
    size_t n;
    for (;;) {
        out = PyMem_New(uint32_t, cap);
        if (!out) { PyErr_NoMemory(); goto done; }
        Py_BEGIN_ALLOW_THREADS
        n = rx_diff_run(op, PASS(v[0]), PASS(v[1]), PASS(v[2]), PASS(v[3]), PASS(v[4]), out, cap);
        Py_END_ALLOW_THREADS
        if (n <= cap) break;
        PyMem_Free(out);
        out = NULL;
        if (n > PY_SSIZE_T_MAX/sizeof(uint32_t)) { PyErr_NoMemory(); goto done; }
        cap = n;
    }
    if (delta) {
        result = unpack_lines(out,n);
        goto done;
    }
    result = PyList_New(n);
    if (!result) goto done;
    for (size_t i=0; i<n; i++) {
        PyObject *x=PyLong_FromUnsignedLong(out[i]);
        if (!x) { Py_CLEAR(result); goto done; }
        PyList_SET_ITEM(result,i,x);
    }
done:
    PyMem_Free(out);
    for (int i=0; i<5; i++) PyMem_Free(v[i].data);
    return result;
}

static PyObject *score(PyObject *self, PyObject *args) {
    PyObject *values;
    Py_ssize_t a,b;
    unsigned int kind;
    Words v={0};
    if (!PyArg_ParseTuple(args,"OnnI",&values,&a,&b,&kind)) return NULL;
    if (a<0 || b<0) return PyErr_Format(PyExc_ValueError,"negative length");
    if (convert(values,&v)<0) { PyMem_Free(v.data); return NULL; }
    double r = rx_diff_score(PASS(v),(size_t)a,(size_t)b,kind);
    PyMem_Free(v.data);
    return PyFloat_FromDouble(r);
}
#include "matcher.h"
#include "formats.h"

static PyMethodDef methods[] = {
    RX_FORMAT_METHODS
    {"dense_tuple",dense_tuple,METH_O,NULL},
    {"index_views",index_views,METH_VARARGS,NULL},
    {"length_score",(PyCFunction)(void(*)(void))length_score,METH_FASTCALL,NULL},
    {"block_score",(PyCFunction)(void(*)(void))block_score,METH_FASTCALL,NULL},
    {"run",run,METH_VARARGS,NULL}, {"score",score,METH_VARARGS,NULL}, {NULL}
};
static PyModuleDef_Slot slots[] = {
#if PY_VERSION_HEX >= 0x030D0000
    {Py_mod_gil, Py_MOD_GIL_NOT_USED},
#endif
    {0,NULL}
};
static struct PyModuleDef module={
    PyModuleDef_HEAD_INIT, "_native", NULL, 0, methods, slots
};
PyMODINIT_FUNC PyInit__native(void) {
    __builtin_cpu_init();
    if (!__builtin_cpu_supports("x86-64-v3")) {
        PyErr_SetString(PyExc_ImportError, "rattlex-difflib requires an x86-64-v3 CPU");
        return NULL;
    }
    return PyModuleDef_Init(&module);
}

#include "common.h"
#include "cache.h"
#include "numbers.h"
#include "string_reader.h"

#define MAX_DEPTH 1024
#define LOCAL_DEPTH 32
#define LOCAL_VALUES 128
#define PREDICT_FIELDS 80
#define CACHE_FIELDS 128
#define PARENT_THRESHOLD 16384

/* Parse in one forward pass. A frame stores the start of its slice of the
 * value stack. Slots hold owned references, including both keys and values.
 * This makes cleanup independent of how far a failed parse progressed. */
typedef struct {
    Py_ssize_t base;
    PyObject *container;
    byte object;
} Frame;

typedef struct {
    Frame *frames;
    PyObject **values;
    Py_ssize_t count;
    Py_ssize_t capacity;
    int depth;
    int parents_first;
    Frame local_frames[LOCAL_DEPTH];
    PyObject *local_values[LOCAL_VALUES];
} Stack;

static NOINLINE int grow_values(Stack *stack) {
    if ((size_t)stack->capacity > PY_SSIZE_T_MAX / (2 * sizeof(PyObject *))) {
        PyErr_NoMemory();
        return 0;
    }
    Py_ssize_t capacity = stack->capacity * 2;
    size_t bytes = (size_t)capacity * sizeof(PyObject *);
    PyObject **ptr;
    if (stack->values == stack->local_values) {
        ptr = PyMem_Malloc(bytes);
        if (ptr) memcpy(ptr, stack->values, sizeof stack->local_values);
    } else {
        ptr = PyMem_Realloc(stack->values, bytes);
    }
    if (!ptr) {
        PyErr_NoMemory();
        return 0;
    }
    stack->values = ptr;
    stack->capacity = capacity;
    return 1;
}

INLINE int push(Stack *stack, PyObject *item) {
    if (UNLIKELY(stack->count == stack->capacity && !grow_values(stack))) {
        Py_DECREF(item);
        return 0;
    }
    stack->values[stack->count++] = item;
    return 1;
}

/* In a large tree the order of the GC list matters. If children are
 * tracked before their parents, the collector can move entire subtrees
 * to the tentative unreachable set and back. Reserve a fully initialized,
 * empty parent when its first nested container begins. Scalar-only
 * containers still use the exact size available at the closing token. */
static NOINLINE int reserve_parent(Frame *frame) {
    if (frame->object) {
        frame->container = PyDict_New();
        if (!frame->container) return 0;
#if PY_VERSION_HEX < 0x030E0000
        /* Older CPython versions initially leave empty dicts untracked.
         * This dict is about to receive a container. A later collection
         * may untrack it again if every value turns out to be atomic. */
        if (!PyObject_GC_IsTracked(frame->container)) PyObject_GC_Track(frame->container);
#endif
    } else {
        frame->container = PyList_New(0);
        if (!frame->container) return 0;
    }
    return 1;
}

INLINE int open_container(Stack *stack, Reader *r, const byte *p) {
    if (UNLIKELY(stack->depth >= LOCAL_DEPTH)) {
        if (stack->depth == LOCAL_DEPTH && stack->frames == stack->local_frames) {
            Frame *ptr = PyMem_Malloc(MAX_DEPTH * sizeof(Frame));
            if (!ptr) {
                PyErr_NoMemory();
                return 0;
            }
            memcpy(ptr, stack->frames, sizeof stack->local_frames);
            stack->frames = ptr;
        } else if (stack->depth == MAX_DEPTH) {
            fail(r, p, "Maximum nesting depth exceeded");
            return 0;
        }
    }
    if (stack->parents_first && stack->depth) {
        Frame *parent = &stack->frames[stack->depth - 1];
        if (!parent->container && (parent->object || parent->base == stack->count) &&
            !reserve_parent(parent))
            return 0;
    }
    Frame *f = &stack->frames[stack->depth++];
    f->container = NULL;
    f->object = *p == '{';
    f->base = stack->count;
    return 1;
}

INLINE void discard_values(Stack *stack, Py_ssize_t base) {
    while (stack->count > base) {
        --stack->count;
        Py_DECREF(stack->values[stack->count]);
    }
}

static NOINLINE PyObject *fill_list(Stack *stack, Frame *f) {
    PyObject *list = f->container;
    for (Py_ssize_t i = f->base; i < stack->count; ++i) {
        if (UNLIKELY(PyList_Append(list, stack->values[i]) < 0)) {
            Py_DECREF(list);
            return NULL;
        }
    }
    discard_values(stack, f->base);
    return list;
}

INLINE PyObject *close_list(Stack *stack) {
    Frame *f = &stack->frames[--stack->depth];
    if (f->container) return fill_list(stack, f);
    Py_ssize_t base = f->base;
    Py_ssize_t n = stack->count - base;
    PyObject *list = PyList_New(n);
    if (UNLIKELY(!list)) return NULL;
    if (n == 2) {
        PyList_SET_ITEM(list, 0, stack->values[base]);
        PyList_SET_ITEM(list, 1, stack->values[base + 1]);
    } else if (n) {
        memcpy(((PyListObject *)list)->ob_item, stack->values + base,
               (size_t)n * sizeof(PyObject *));
    }
    stack->count = base; /* list now owns these references */
    return list;
}

INLINE PyObject *close_dict(Stack *stack) {
    Frame *f = &stack->frames[--stack->depth];
    Py_ssize_t base = f->base;
    Py_ssize_t n = (stack->count - base) / 2;
    /* Let small dicts keep CPython's compact Unicode-key table. Beyond
     * ten fields, presizing avoids several rounds of allocation and rehash. */
    PyObject *dict = f->container;
    if (!dict) dict = n > 10 ? _PyDict_NewPresized(n) : PyDict_New();
    if (UNLIKELY(!dict)) return NULL;
    for (Py_ssize_t i = base; i < stack->count; i += 2) {
        if (UNLIKELY(PyDict_SetItem(dict, stack->values[i], stack->values[i + 1]) < 0)) {
            Py_DECREF(dict);
            return NULL;
        }
    }
    discard_values(stack, base);
    return dict;
}

INLINE const byte *skip_space(const byte *p, const byte *end) {
    /* Most boundaries need zero or one byte. Newline + indentation is
     * common enough to consume a whole run of spaces in parallel. */
    static const byte ws[256] = {[' '] = 1, ['\r'] = 1, ['\n'] = 1, ['\t'] = 1};
    while (ws[*p]) {
        ++p;
#ifdef JETJSON_WORDS
        if (*p == ' ') {
            while (end - p >= 8) {
                uint64_t other = load64(p) ^ UINT64_C(0x2020202020202020);
                if (other) {
                    p += __builtin_ctzll(other) / 8;
                    break;
                }
                p += 8;
            }
        }
#else
        (void)end;
#endif
    }
    return p;
}

static PyObject *parse(Reader *r, const byte *start, Stack *stack) {
    const byte *end = r->end;
    const byte *p = skip_space(start, end);
    PyObject *item;
    const byte *field_start;
    Entry *prediction;

value:
    switch (*p) {
        case '"':
            item = read_string(r, &p, STRING_VALUE);
            break;
        case '{': {
            if (UNLIKELY(!open_container(stack, r, p))) return NULL;
            ++p;
            uintptr_t parent = (stack->depth > 1 && stack->frames[stack->depth - 2].object)
                                   ? (uintptr_t)stack->values[stack->count - 1]
                                   : 0;
            prediction = &r->cache->fields[(stack->depth + (parent >> 4)) & (FIRST_SLOTS - 1)];
            goto key;
        }
        case '[':
            if (UNLIKELY(!open_container(stack, r, p))) return NULL;
            p = skip_space(p + 1, end);
            if (*p == ']') goto finish_array;
            /* A numeric prefix stays in a tight loop. Mixed arrays resume
             * the full grammar as soon as a different value appears. */
            if (is_digit(*p) || *p == '-') {
                do {
                    item = read_number(r, &p);
                    if (UNLIKELY(!item || !push(stack, item))) return NULL;
                    p = skip_space(p, end);
                    if (*p == ']') goto finish_array;
                    if (*p != ',') return fail(r, p, "Expected ',' or ']'");
                    p = skip_space(p + 1, end);
                } while (is_digit(*p) || *p == '-');
            }
            goto value;
        case 'n':
            if (UNLIKELY(end - p < 4 || memcmp(p, "null", 4))) goto bad_value;
            item = Py_NewRef(Py_None);
            p += 4;
            break;
        case 't':
            if (UNLIKELY(end - p < 4 || memcmp(p, "true", 4))) goto bad_value;
            item = Py_NewRef(Py_True);
            p += 4;
            break;
        case 'f':
            if (UNLIKELY(end - p < 5 || memcmp(p, "false", 5))) goto bad_value;
            item = Py_NewRef(Py_False);
            p += 5;
            break;
        default:
            if (UNLIKELY(!is_digit(*p) && *p != '-')) goto bad_value;
            item = read_number(r, &p);
            break;
    }
done:
    if (UNLIKELY(!item)) return NULL;
    p = skip_space(p, end);
    if (UNLIKELY(!stack->depth)) {
        if (LIKELY(p == end)) return item;
        Py_DECREF(item);
        return fail(r, p, "Extra data");
    }
    if (UNLIKELY(!push(stack, item))) return NULL;
    if (stack->frames[stack->depth - 1].object) {
        if (*p == ',') {
            ++p;
            prediction = NULL;
            if (stack->count - stack->frames[stack->depth - 1].base < 2 * PREDICT_FIELDS) {
                uintptr_t prev = (uintptr_t)stack->values[stack->count - 2];
                unsigned slot =
                    (unsigned)((prev >> 4) ^ (prev >> 17) ^ ((unsigned)stack->depth * 233u)) &
                    (FIELD_SLOTS - 1);
                prediction = &r->cache->fields[FIRST_SLOTS + slot];
            }
            goto key;
        }
        if (UNLIKELY(*p != '}')) return fail(r, p, "Expected ',' or '}'");
    finish_object:
        ++p;
        item = close_dict(stack);
        goto done;
    }
    if (*p == ',') {
        p = skip_space(p + 1, end);
        goto value;
    }
    if (UNLIKELY(*p != ']')) return fail(r, p, "Expected ',' or ']'");
finish_array:
    ++p;
    item = close_list(stack);
    goto done;

key:
    /* The first field at this depth or the field following this key is
     * often predictable across records. A hint is only usable after an
     * exact comparison of the entire validated prefix through the colon. */
    if (prediction && prediction->size && end - p >= prediction->size &&
        same_bytes(prediction->data, p, prediction->size, end)) {
        p = skip_space(p + prediction->size, end);
        if (UNLIKELY(!push(stack, Py_NewRef(prediction->str)))) return NULL;
        goto value;
    }
    field_start = p;
    p = skip_space(p, end);
    if (UNLIKELY(*p != '"')) {
        if (*p == '}' && stack->count == stack->frames[stack->depth - 1].base) goto finish_object;
        return fail(r, p, "Expected a quoted object key");
    }
    /* Very wide objects often have one-off keys. Keep those from
     * evicting the hot keys of smaller objects nested inside them. */
    Py_ssize_t fields = stack->count - stack->frames[stack->depth - 1].base;
    item = read_string(r, &p, fields < 2 * CACHE_FIELDS ? OBJECT_KEY : UNCACHED_KEY);
    if (UNLIKELY(!item || !push(stack, item))) return NULL;
    p = skip_space(p, end);
    if (UNLIKELY(*p != ':')) return fail(r, p, "Expected ':'");
    ++p;
    if (prediction && p - field_start <= TOKEN_LIMIT) {
        Py_XSETREF(prediction->str, Py_NewRef(item));
        prediction->size = (byte)(p - field_start);
        copy_short(prediction->data, field_start, prediction->size);
    }
    p = skip_space(p, end);
    goto value;

bad_value:
    return fail(r, p, "Expected a JSON value");
}

static void raise_error(const char *reason, PyObject *doc, Py_ssize_t position) {
    PyObject *json = PyImport_ImportModule("json");
    if (!json) return;
    PyObject *cls = PyObject_GetAttrString(json, "JSONDecodeError");
    Py_DECREF(json);
    if (!cls) return;
    PyObject *exc = PyObject_CallFunction(cls, "sOn", reason, doc, position);
    if (exc) {
        PyErr_SetObject(cls, exc);
        Py_DECREF(exc);
    }
    Py_DECREF(cls);
}

static void report_error(Reader *r, const byte *start) {
    /* Convert a byte offset to the character index used by JSONDecodeError.
     * Replacement is only for diagnostics on ill-formed input. */
    PyObject *doc = PyUnicode_DecodeUTF8((const char *)start, r->end - start, "replace");
    if (!doc) return;
    PyObject *prefix = PyUnicode_DecodeUTF8((const char *)start, r->bad - start, "replace");
    if (prefix) {
        raise_error(r->reason, doc, PyUnicode_GET_LENGTH(prefix));
        Py_DECREF(prefix);
    }
    Py_DECREF(doc);
}

static PyObject *loads(PyObject *module, PyObject *arg) {
    PyObject *owned = NULL;
    Py_ssize_t length;
    const byte *data;
    if (PyBytes_Check(arg)) {
        length = PyBytes_GET_SIZE(arg);
        data = (const byte *)PyBytes_AS_STRING(arg);
    } else if (PyUnicode_Check(arg)) {
        data = (const byte *)PyUnicode_AsUTF8AndSize(arg, &length);
        if (UNLIKELY(!data)) {
            if (PyErr_ExceptionMatches(PyExc_UnicodeEncodeError)) {
                PyErr_Clear();
                Py_ssize_t pos = 0;
                while (pos < PyUnicode_GET_LENGTH(arg) &&
                       !Py_UNICODE_IS_SURROGATE(PyUnicode_READ_CHAR(arg, pos)))
                    ++pos;
                raise_error("Unpaired surrogate", arg, pos);
            }
            return NULL;
        }
    } else if (PyByteArray_Check(arg) || PyMemoryView_Check(arg)) {
        /* Take a snapshot. The exporter may be mutable, lack a sentinel or
         * be changed by Python code during an allocation or GC callback. */
        owned = PyBytes_FromObject(arg);
        if (!owned) return NULL;
        data = (const byte *)PyBytes_AS_STRING(owned);
        length = PyBytes_GET_SIZE(owned);
    } else {
        PyErr_SetString(PyExc_TypeError, "loads() expects str, bytes, bytearray or memoryview");
        return NULL;
    }
    /* The only two-byte empty containers need no parsing workspace. */
    if (length == 2) {
        if (data[0] == '[' && data[1] == ']') {
            Py_XDECREF(owned);
            return PyList_New(0);
        }
        if (data[0] == '{' && data[1] == '}') {
            Py_XDECREF(owned);
            return PyDict_New();
        }
    }
    Reader r = {0};
    r.end = data + length;
#ifdef Py_GIL_DISABLED
    ModuleState *state = PyModule_GetState(module);
    size_t generation;
    r.cache = take_cache(state, &generation);
    if (!r.cache) {
        Py_XDECREF(owned);
        return NULL;
    }
#else
    r.cache = PyModule_GetState(module);
#endif
    Stack stack;
    stack.frames = stack.local_frames;
    stack.values = stack.local_values;
    stack.count = stack.depth = 0;
    stack.capacity = LOCAL_VALUES;
#ifdef Py_GIL_DISABLED
    /* The free-threaded collector scans the heap, not a generation list. */
    stack.parents_first = 0;
#else
    stack.parents_first = length >= PARENT_THRESHOLD && PyGC_IsEnabled();
#endif
    PyObject *result = parse(&r, data, &stack);
    discard_values(&stack, 0);
    while (stack.depth) {
        --stack.depth;
        Py_XDECREF(stack.frames[stack.depth].container);
    }
    if (stack.values != stack.local_values) PyMem_Free(stack.values);
    if (stack.frames != stack.local_frames) PyMem_Free(stack.frames);
    if (r.scratch) PyMem_Free(r.scratch);
#ifdef Py_GIL_DISABLED
    give_cache(state, r.cache, generation);
#endif
    if (UNLIKELY(!result && r.reason)) report_error(&r, data);
    Py_XDECREF(owned);
    return result;
}

static PyObject *clear_cache(PyObject *module, PyObject *unused) {
    (void)unused;
    release_cache(module);
    Py_RETURN_NONE;
}

static void destroy_module(void *module) {
    release_cache((PyObject *)module);
}

static PyMethodDef methods[] = {
    {"loads", loads, METH_O, "loads(data, /)\n--\n\nDecode a single UTF-8 JSON document."},
    {"clear_cache", clear_cache, METH_NOARGS,
     "clear_cache()\n--\n\nRelease cached strings and small integers."},
    {NULL, NULL, 0, NULL}};

static PyModuleDef_Slot slots[] = {
#if PY_VERSION_HEX >= 0x030C0000
    {Py_mod_multiple_interpreters, Py_MOD_PER_INTERPRETER_GIL_SUPPORTED},
#endif
#ifdef Py_GIL_DISABLED
    {Py_mod_gil, Py_MOD_GIL_NOT_USED},
#endif
    {0, NULL}};

static struct PyModuleDef definition = {
    .m_base = PyModuleDef_HEAD_INIT,
    .m_name = "jetjson._core",
    .m_size = sizeof(ModuleState),
    .m_methods = methods,
    .m_slots = slots,
    .m_clear = release_cache,
    .m_free = destroy_module,
};

PyMODINIT_FUNC PyInit__core(void) {
    return PyModuleDef_Init(&definition);
}

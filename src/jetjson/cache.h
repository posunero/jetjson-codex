#ifndef JETJSON_CACHE_H
#define JETJSON_CACHE_H

#include "common.h"

/* Only exact str/int objects are retained, never an input buffer, list,
 * dictionary, or application object. None of these references can cycle. */
static void clear_entries(Entry *entries, size_t n) {
    for (size_t i = 0; i < n; ++i) {
        entries[i].size = 0;
        memset(entries[i].data, 0, TOKEN_LIMIT);
        Py_CLEAR(entries[i].str);
    }
}

static void reset_cache(Cache *cache) {
    for (size_t i = 257; i < INT_SLOTS; ++i) Py_CLEAR(cache->small_ints[i]);
    clear_entries(cache->fields, FIELD_SLOTS + FIRST_SLOTS);
    clear_entries(cache->keys, STRING_SLOTS);
    clear_entries(cache->values, VALUE_SLOTS);
#ifdef JETJSON_WORDS
    for (size_t i = 0; i < LABEL_SLOTS; ++i) {
        cache->labels[i].tag = cache->labels[i].recent = 0;
        Py_CLEAR(cache->labels[i].str);
    }
    memset(cache->recent, 0, sizeof cache->recent);
    for (size_t i = 0; i < STRING_SLOTS; ++i) {
        cache->short_values[i].text = 0;
        Py_CLEAR(cache->short_values[i].str);
    }
#endif
}

#ifdef Py_GIL_DISABLED
/* Each concurrent decoder owns its cache for the whole parse. The mutex
 * only protects pool membership. Never hold it over allocations, decrefs,
 * or decoding. A clear invalidates in-flight caches at check-in. */
#define POOL_SIZE 4
typedef struct {
    PyMutex mutex;
    Cache *idle[POOL_SIZE];
    unsigned count;
    size_t generation;
} ModuleState;

static Cache *take_cache(ModuleState *state, size_t *generation) {
    PyMutex_Lock(&state->mutex);
    Cache *cache = state->count ? state->idle[--state->count] : NULL;
    *generation = state->generation;
    PyMutex_Unlock(&state->mutex);
    if (!cache) {
        cache = PyMem_Calloc(1, sizeof(Cache));
        if (!cache) PyErr_NoMemory();
    }
    return cache;
}

static void give_cache(ModuleState *state, Cache *cache, size_t generation) {
    PyMutex_Lock(&state->mutex);
    if (state->count < POOL_SIZE && state->generation == generation) {
        state->idle[state->count++] = cache;
        cache = NULL;
    }
    PyMutex_Unlock(&state->mutex);
    if (cache) {
        reset_cache(cache);
        PyMem_Free(cache);
    }
}

static int release_cache(PyObject *module) {
    ModuleState *state = PyModule_GetState(module);
    if (!state) return 0;
    Cache *idle[POOL_SIZE];
    PyMutex_Lock(&state->mutex);
    unsigned count = state->count;
    memcpy(idle, state->idle, count * sizeof(Cache *));
    state->count = 0;
    ++state->generation;
    PyMutex_Unlock(&state->mutex);
    for (unsigned i = 0; i < count; ++i) {
        reset_cache(idle[i]);
        PyMem_Free(idle[i]);
    }
    return 0;
}
#else
typedef Cache ModuleState;

static int release_cache(PyObject *module) {
    Cache *cache = PyModule_GetState(module);
    if (cache) reset_cache(cache);
    return 0;
}
#endif

#endif

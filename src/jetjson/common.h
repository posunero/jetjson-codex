#ifndef JETJSON_COMMON_H
#define JETJSON_COMMON_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <stdint.h>
#include <limits.h>
#include <float.h>
#include <string.h>

#if defined(__GNUC__) || defined(__clang__)
#define LIKELY(x) __builtin_expect(!!(x), 1)
#define UNLIKELY(x) __builtin_expect(!!(x), 0)
#define INLINE static inline __attribute__((always_inline))
#define NOINLINE __attribute__((noinline))
#else
#define LIKELY(x) (x)
#define UNLIKELY(x) (x)
#define INLINE static inline
#define NOINLINE
#endif

/* The portable build is useful for checking the scalar paths on x86. */
#if !defined(JETJSON_PORTABLE) && !defined(JETJSON_NO_SIMD) &&                                     \
    (defined(__SSE2__) || defined(_M_X64))
#define JETJSON_SSE2 1
#endif
#if !defined(JETJSON_PORTABLE) && PY_LITTLE_ENDIAN && (defined(__GNUC__) || defined(__clang__))
#define JETJSON_WORDS 1
#endif

typedef unsigned char byte;

/* All input owners guarantee one trailing zero byte. The sentinel makes a
 * single-byte peek safe even at end. Wider loads have explicit range checks. */
INLINE uint64_t load64(const byte *p) {
    uint64_t v;
    memcpy(&v, p, sizeof v);
    return v;
}

INLINE uint32_t load32(const byte *p) {
    uint32_t v;
    memcpy(&v, p, sizeof v);
    return v;
}

#define INT_SLOTS 8192
#define STRING_INDEX_BITS 11
#define STRING_SLOTS (1u << STRING_INDEX_BITS)
#ifdef JETJSON_WORDS
#define VALUE_INDEX_BITS 10
#define RECENT_SLOTS 256
#define LABEL_BITS 11
#define LABEL_SLOTS (1u << LABEL_BITS)
#define LABEL_LIMIT 32
#define LABEL_MISSES 128
#else
#define VALUE_INDEX_BITS STRING_INDEX_BITS
#endif
#define VALUE_SLOTS (1u << VALUE_INDEX_BITS)
#define FIRST_SLOTS 128
#define FIELD_SLOTS 1024
#define TOKEN_LIMIT 48

typedef enum { STRING_VALUE, OBJECT_KEY, UNCACHED_KEY } StringRole;

typedef struct {
    PyObject *str;
    unsigned char size;
    byte data[TOKEN_LIMIT];
} Entry;

#ifdef JETJSON_WORDS
typedef struct {
    uint64_t text;
    PyObject *str;
} ShortEntry;

typedef struct {
    PyObject *str;
    uint32_t tag;
    uint32_t recent;
} Label;
#endif

typedef struct {
#ifdef JETJSON_WORDS
    uint32_t recent[RECENT_SLOTS];
    ShortEntry short_values[STRING_SLOTS];
#endif
    PyObject *small_ints[INT_SLOTS];
    Entry fields[FIELD_SLOTS + FIRST_SLOTS];
    Entry keys[STRING_SLOTS];
    Entry values[VALUE_SLOTS];
#ifdef JETJSON_WORDS
    Label labels[LABEL_SLOTS];
#endif
} Cache;

typedef struct {
    const byte *end;
    const byte *bad;
    const char *reason;
    Cache *cache;
#ifdef JETJSON_WORDS
    unsigned label_misses;
#endif
    Py_UCS4 *scratch;
    size_t capacity;
} Reader;

INLINE PyObject *fail(Reader *r, const byte *at, const char *reason) {
    r->bad = at;
    r->reason = reason;
    return NULL;
}

#endif

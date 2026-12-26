#ifndef JETJSON_STRINGS_H
#define JETJSON_STRINGS_H

#include "common.h"

#ifdef JETJSON_SSE2
#include <emmintrin.h>
#ifdef _MSC_VER
#include <intrin.h>
#endif
INLINE unsigned low_bit(unsigned mask) {
#ifdef _MSC_VER
    unsigned long bit;
    _BitScanForward(&bit, mask);
    return (unsigned)bit;
#else
    return (unsigned)__builtin_ctz(mask);
#endif
}
#endif

#if defined(JETJSON_SSE2) && defined(__x86_64__) && (defined(__GNUC__) || defined(__clang__))
#define JETJSON_X86_DISPATCH 1
#include <immintrin.h>

/* Only entered after a first block without a terminator. Build the wide
 * scanner separately so the wheel still runs on baseline x86-64. */
__attribute__((target("avx2"))) static const byte *scan_long(const byte *p, const byte *end,
                                                             int *high) {
    unsigned nonascii = (unsigned)*high;
    do {
        __m256i x = _mm256_loadu_si256((const __m256i *)p);
        __m256i q = _mm256_cmpeq_epi8(x, _mm256_set1_epi8('"'));
        __m256i b = _mm256_cmpeq_epi8(x, _mm256_set1_epi8('\\'));
        __m256i c = _mm256_cmpeq_epi8(x, _mm256_min_epu8(x, _mm256_set1_epi8(31)));
        unsigned stop = (unsigned)_mm256_movemask_epi8(_mm256_or_si256(_mm256_or_si256(q, b), c));
        unsigned hi = (unsigned)_mm256_movemask_epi8(x);
        if (stop) {
            unsigned len = (unsigned)__builtin_ctz(stop);
            *high = (nonascii | (hi & ((1u << len) - 1))) != 0;
            return p + len;
        }
        nonascii |= hi;
        p += 32;
    } while (end - p >= 32);
    while (*p >= 32 && *p != '"' && *p != '\\') nonascii |= *p++ >> 7;
    *high = nonascii != 0;
    return p;
}
#endif

/* Find the first quote, backslash, or raw control character. Bytes with
 * their top bit set are ordinary input here; UTF-8 decoding checks them. */
INLINE const byte *scan_string(const byte *p, const byte *end, int *high) {
    unsigned nonascii = 0;
#ifdef JETJSON_SSE2
    while (end - p >= 16) {
        __m128i x = _mm_loadu_si128((const __m128i *)p);
        __m128i quotes = _mm_cmpeq_epi8(x, _mm_set1_epi8('"'));
        __m128i slashes = _mm_cmpeq_epi8(x, _mm_set1_epi8('\\'));
        __m128i small = _mm_cmpeq_epi8(x, _mm_min_epu8(x, _mm_set1_epi8(31)));
        unsigned stop =
            (unsigned)_mm_movemask_epi8(_mm_or_si128(_mm_or_si128(quotes, slashes), small));
        unsigned hi = (unsigned)_mm_movemask_epi8(x);
        if (stop) {
            unsigned len = low_bit(stop);
            *high = nonascii | (hi & ((1u << len) - 1));
            return p + len;
        }
        nonascii |= hi;
        p += 16;
#ifdef JETJSON_X86_DISPATCH
        if (end - p >= 32 && __builtin_cpu_supports("avx2")) {
            *high = nonascii;
            return scan_long(p, end, high);
        }
#endif
    }
#elif defined(JETJSON_WORDS)
    /* Wide integer loads also give little-endian targets without SSE2
     * a parallel scanner. Borrow can affect later bytes, never the first
     * matching byte, which is the only position we consume. */
    const uint64_t ones = UINT64_C(0x0101010101010101);
    const uint64_t top = ones * 0x80;
    while (end - p >= 8) {
        uint64_t x = load64(p);
        uint64_t q = x ^ (ones * '"');
        uint64_t b = x ^ (ones * '\\');
        uint64_t mask = (((x - ones * 32) & ~x) | ((q - ones) & ~q) | ((b - ones) & ~b)) & top;
        if (mask) {
            unsigned n = (unsigned)__builtin_ctzll(mask) / 8;
            *high = nonascii || (x & top & ((UINT64_C(1) << (8 * n)) - 1));
            return p + n;
        }
        nonascii |= (x & top) != 0;
        p += 8;
    }
#else
    (void)end;
#endif
    while (*p >= 32 && *p != '"' && *p != '\\') {
        nonascii |= *p++ >> 7;
    }
    *high = nonascii;
    return p;
}

/* The overlapping start/end copies keep short strings out of libc. */
INLINE void copy_short(byte *dest, const byte *src, size_t n) {
    if (n >= 16) {
        memcpy(dest, src, n);
    } else if (n >= 8) {
        memcpy(dest, src, 8);
        memcpy(dest + n - 8, src + n - 8, 8);
    } else if (n >= 4) {
        memcpy(dest, src, 4);
        memcpy(dest + n - 4, src + n - 4, 4);
    } else {
        dest[0] = src[0];
        dest[n >> 1] = src[n >> 1];
        dest[n - 1] = src[n - 1];
    }
}

INLINE int same_bytes(const byte *a, const byte *b, size_t n, const byte *end) {
#ifdef JETJSON_SSE2
    if (n <= 16 && end - b >= 16) {
        __m128i x = _mm_loadu_si128((const __m128i *)a);
        __m128i y = _mm_loadu_si128((const __m128i *)b);
        unsigned eq = (unsigned)_mm_movemask_epi8(_mm_cmpeq_epi8(x, y));
        return (~eq & ((1u << n) - 1)) == 0;
    }
#endif
    (void)end;
    return !memcmp(a, b, n);
}

INLINE PyObject *make_ascii(const byte *s, Py_ssize_t len) {
    if (len == 1) return PyUnicode_FromOrdinal(*s);
    if (len == 0) return PyUnicode_FromStringAndSize("", 0);
    PyObject *out = PyUnicode_New(len, 127);
    if (out) copy_short(PyUnicode_1BYTE_DATA(out), s, (size_t)len);
    return out;
}

#include "utf8.h"

/* Each slot is a single candidate, never a probe chain. Compare all the
 * bytes, even on a hash match. The key and value caches are independent. */
INLINE uint32_t string_hash(const byte *s, size_t n) {
    uint32_t x;
    if (n >= 4)
        x = load32(s) ^ (load32(s + n - 4) * 0x9e3779b1U);
    else
        x = ((uint32_t)s[0] << 16) | ((uint32_t)s[n >> 1] << 8) | s[n - 1];
    return (x + (uint32_t)n) * 0x85ebca6bU;
}

#ifdef JETJSON_WORDS
/* The first and last words select a candidate for ASCII values of 9 to
 * LABEL_LIMIT bytes. The bottom six tag bits hold the full, nonzero length.
 * This makes the exact comparison safe even if both ends are identical
 * but the middle differs. An empty slot has tag zero. */
_Static_assert(LABEL_LIMIT <= 63, "The label length must fit in six bits");
static NOINLINE PyObject *label_ascii(Reader *r, const byte *s, size_t n) {
    uint64_t first = load64(s);
    uint64_t last = load64(s + n - 8);
    uint64_t hash = (first ^ ((last << 27) | (last >> 37)) ^ n) * UINT64_C(0x9e3779b97f4a7c15);
    uint32_t tag = ((uint32_t)hash & ~63u) | (uint32_t)n;
    Label *slot = &r->cache->labels[hash >> (64 - LABEL_BITS)];
    if (slot->tag == tag && !memcmp(PyUnicode_1BYTE_DATA(slot->str), s, n)) {
        /* Each hit cancels up to three misses. When most values are
         * distinct, stop probing for the rest of this document. */
        r->label_misses = r->label_misses < 3 ? 0 : r->label_misses - 3;
        return Py_NewRef(slot->str);
    }
    ++r->label_misses;
    if (slot->recent != tag) {
        slot->recent = tag;
        return make_ascii(s, n);
    }
    PyObject *value = make_ascii(s, n);
    if (value) {
        slot->tag = tag;
        Py_XSETREF(slot->str, Py_NewRef(value));
    }
    return value;
}

/* The scanner already ruled out control characters. Zero padding is
 * therefore unambiguous, and the single word compares the whole string,
 * including its length. The caller checked that eight bytes are readable. */
INLINE PyObject *short_ascii(Cache *cache, const byte *s, Py_ssize_t len) {
    uint64_t text = load64(s) << (64 - 8 * len);
    uint64_t hash = (text ^ (text >> 32)) * UINT64_C(0x9e3779b97f4a7c15);
    unsigned index = (unsigned)(hash >> (64 - STRING_INDEX_BITS));
    ShortEntry *slot = &cache->short_values[index];
    if (slot->text == text) return Py_NewRef(slot->str);

    /* Check for another recent occurrence before replacing a value. A hash
     * collision can change admission but can never supply a result. */
    uint32_t *recent = &cache->recent[index & (RECENT_SLOTS - 1)];
    if (*recent != (uint32_t)(hash >> 32)) {
        *recent = (uint32_t)(hash >> 32);
        return make_ascii(s, len);
    }
    PyObject *value = make_ascii(s, len);
    if (!value) return NULL;
    slot->text = text;
    Py_XSETREF(slot->str, Py_NewRef(value));
    return value;
}
#endif

INLINE PyObject *plain_string(Reader *r, const byte *s, Py_ssize_t len, int high, StringRole role) {
    if (role == UNCACHED_KEY || len <= 1 || len > (role == OBJECT_KEY || high ? TOKEN_LIMIT : 8)) {
#ifdef JETJSON_WORDS
        if (role == STRING_VALUE && !high && r->label_misses < LABEL_MISSES &&
            (size_t)(len - 9) <= LABEL_LIMIT - 9)
            return label_ascii(r, s, (size_t)len);
#endif
        return high ? make_utf8(r, s, len) : make_ascii(s, len);
    }
#ifdef JETJSON_WORDS
    if (role == STRING_VALUE && !high && r->end - s >= 8) return short_ascii(r->cache, s, len);
#endif
    uint32_t hash = string_hash(s, (size_t)len);
    Entry *slot = role == OBJECT_KEY ? &r->cache->keys[hash >> (32 - STRING_INDEX_BITS)]
                                     : &r->cache->values[hash >> (32 - VALUE_INDEX_BITS)];
    if (slot->size == len && same_bytes(slot->data, s, (size_t)len, r->end))
        return Py_NewRef(slot->str);

    PyObject *value = high ? make_utf8(r, s, len) : make_ascii(s, len);
    if (!value) return NULL;
    copy_short(slot->data, s, (size_t)len);
    slot->size = (byte)len;
    Py_XSETREF(slot->str, Py_NewRef(value));
    return value;
}

/* The sentinel 255 lets us check all four hex nibbles at once. */
INLINE unsigned hex_quad(const byte *p) {
    // clang-format off
    static const unsigned char hex[256] = {
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
          0,   1,   2,   3,   4,   5,   6,   7,   8,   9, 255, 255, 255, 255, 255, 255,
        255,  10,  11,  12,  13,  14,  15, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255,  10,  11,  12,  13,  14,  15, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
        255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255,
    };
    // clang-format on
    unsigned a = hex[p[0]], b = hex[p[1]], c = hex[p[2]], d = hex[p[3]];
    if (UNLIKELY((a | b | c | d) > 15)) return 0x10000;
    return (a << 12) | (b << 8) | (c << 4) | d;
}

static NOINLINE PyObject *escaped_string(Reader *r, const byte **cursor, const byte *start,
                                         const byte *p, int high) {
    const byte *segment = start;
    const byte *end = r->end;
    size_t written = 0;
    for (;;) {
        size_t n = (size_t)(p - segment);
        if (written + n + 1 > r->capacity && !reserve_text(r, written + n + 1)) return NULL;
        if (high) {
            Py_UCS4 *next = utf8_span(r, r->scratch + written, segment, p);
            if (!next) return NULL;
            written = (size_t)(next - r->scratch);
        } else if (n) {
            for (size_t i = 0; i < n; ++i) r->scratch[written + i] = segment[i];
            written += n;
        }
        if (*p == '"') {
            *cursor = p + 1;
            return PyUnicode_FromKindAndData(PyUnicode_4BYTE_KIND, r->scratch, (Py_ssize_t)written);
        }
        if (*p != '\\')
            return fail(r, p, p == end ? "Unterminated string" : "Invalid control character");
        do {
            ++p;
            unsigned c = *p;
            switch (c) {
                case '"':
                case '\\':
                case '/':
                    break;
                case 't':
                    c = '\t';
                    break;
                case 'n':
                    c = '\n';
                    break;
                case 'r':
                    c = '\r';
                    break;
                case 'b':
                    c = '\b';
                    break;
                case 'f':
                    c = '\f';
                    break;
                case 'u': {
                    if (end - p < 5) return fail(r, p, "Truncated \\u escape");
                    c = hex_quad(p + 1);
                    if (c > 0xffff) return fail(r, p, "Invalid \\u escape");
                    p += 4;
                    if (c >= 0xd800 && c <= 0xdfff) {
                        if (c > 0xdbff || end - p < 7 || p[1] != '\\' || p[2] != 'u')
                            return fail(r, p - 5, "Unpaired surrogate");
                        unsigned low = hex_quad(p + 3);
                        if (low < 0xdc00 || low > 0xdfff)
                            return fail(r, p + 1, "Invalid low surrogate");
                        c = 0x10000 + ((c - 0xd800) << 10) + (low - 0xdc00);
                        p += 6;
                    }
                    break;
                }
                default:
                    return fail(r, p - 1, "Invalid escape");
            }
            r->scratch[written++] = c;
            ++p;
            /* Short runs of literal ASCII between escapes are common in
             * multilingual text. Keep them in the same output loop. */
            if (*p != '\\') {
                size_t limit = r->capacity - written;
                if (limit > 12) limit = 12;
                while (limit && (unsigned)(*p - 32) < 96 && *p != '"' && *p != '\\') {
                    r->scratch[written++] = *p++;
                    --limit;
                }
                if (*p == '"') {
                    *cursor = p + 1;
                    return PyUnicode_FromKindAndData(PyUnicode_4BYTE_KIND, r->scratch,
                                                     (Py_ssize_t)written);
                }
            }
        } while (*p == '\\' && written < r->capacity);
        segment = p;
        p = scan_string(segment, end, &high);
    }
}

/* Most escaped URLs, quotations and newlines are still pure ASCII.
 * Keep them in one-byte form. Restart on the general path if needed. */
static NOINLINE PyObject *ascii_escapes(Reader *r, const byte **cursor, const byte *start,
                                        const byte *first) {
    static const byte slash[256] = {['"'] = '"',  ['\\'] = '\\', ['/'] = '/',  ['t'] = '\t',
                                    ['b'] = '\b', ['f'] = '\f',  ['n'] = '\n', ['r'] = '\r'};
    const byte *p = first, *seg = start;
    size_t written = 0;
    for (;;) {
        size_t n = (size_t)(p - seg);
        if (written + n + 1 > r->capacity * 4 && !reserve_text(r, (written + n) / 4 + 1))
            return NULL;
        byte *out = (byte *)r->scratch;
        if (n) memcpy(out + written, seg, n);
        written += n;
        if (*p == '"') {
            *cursor = p + 1;
            return make_ascii(out, (Py_ssize_t)written);
        }
        if (*p != '\\')
            return fail(r, p, p == r->end ? "Unterminated string" : "Invalid control character");
        byte c = slash[p[1]];
        if (!c) break;
        out[written++] = c;
        seg = p + 2;
        int high;
        p = scan_string(seg, r->end, &high);
        if (high) break;
    }
    return escaped_string(r, cursor, start, first, 0);
}

INLINE PyObject *read_string(Reader *r, const byte **cursor, StringRole role) {
    const byte *start = *cursor + 1;
    int high;
    const byte *p = scan_string(start, r->end, &high);
    if (LIKELY(*p == '"')) {
        *cursor = p + 1;
        return plain_string(r, start, p - start, high, role);
    }
    if (*p == '\\') {
        if (!high && p[1] != 'u') return ascii_escapes(r, cursor, start, p);
        return escaped_string(r, cursor, start, p, high);
    }
    return fail(r, p, p == r->end ? "Unterminated string" : "Invalid control character");
}

#endif

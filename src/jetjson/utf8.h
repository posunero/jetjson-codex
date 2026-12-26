#ifndef JETJSON_UNICODE_H
#define JETJSON_UNICODE_H

#include "common.h"

/* Reuse the temporary code point buffer across strings within a single call.
 * It never points into the input and is always freed, including on error. */
static int reserve_text(Reader *r, size_t needed) {
    if (needed > (size_t)PY_SSIZE_T_MAX / sizeof(Py_UCS4)) {
        PyErr_NoMemory();
        return 0;
    }
    size_t cap = r->capacity ? r->capacity : 256;
    while (cap < needed) cap *= 2;
    Py_UCS4 *buf = PyMem_Realloc(r->scratch, cap * sizeof(Py_UCS4));
    if (!buf) {
        PyErr_NoMemory();
        return 0;
    }
    r->scratch = buf;
    r->capacity = cap;
    return 1;
}

#ifdef JETJSON_X86_DISPATCH
#include "utf8_mixed.h"

/* Fast runs of one UTF-8 width. Match the full byte pattern and check the
 * decoded values for shortest form, surrogates and the Unicode limit.
 * Mixed runs and partial blocks resume in utf8_span. */
__attribute__((target("ssse3"))) static Py_UCS4 *uniform_utf8(Py_UCS4 *dest, const byte **cursor,
                                                              const byte *end) {
    const byte *p = *cursor;
    do {
        __m128i x = _mm_loadu_si128((const __m128i *)p);
        unsigned tail = (unsigned)_mm_movemask_epi8(_mm_cmplt_epi8(x, _mm_set1_epi8(-64)));
        if (tail == 0xaaaa) {
            __m128i prefix = _mm_and_si128(x, _mm_set1_epi16((short)0xc0e0));
            __m128i legal = _mm_cmpeq_epi16(prefix, _mm_set1_epi16((short)0x80c0));
            __m128i first = _mm_slli_epi16(_mm_and_si128(x, _mm_set1_epi16(31)), 6);
            __m128i last = _mm_srli_epi16(_mm_and_si128(x, _mm_set1_epi16(0x3f00)), 8);
            __m128i value = _mm_or_si128(first, last);
            legal = _mm_and_si128(legal, _mm_cmpgt_epi16(value, _mm_set1_epi16(127)));
            if (_mm_movemask_epi8(legal) != 0xffff) break;
            _mm_storeu_si128((__m128i *)dest, _mm_unpacklo_epi16(value, _mm_setzero_si128()));
            _mm_storeu_si128((__m128i *)(dest + 4), _mm_unpackhi_epi16(value, _mm_setzero_si128()));
            dest += 8;
            p += 16;
        } else if ((tail & 0xfff) == 0xdb6 || tail == 0xeeee) {
            /* Four groups of [0,1110bbbb,10cccccc,10dddddd] or four
             * full-width sequences. Multiply adjacent payloads by 64 and
             * adjacent pairs by 4096 to recover code points. */
            int three = (tail & 0xfff) == 0xdb6;
            __m128i prefix_mask, required;
            if (three) {
                __m128i expand =
                    _mm_setr_epi8(-1, 0, 1, 2, -1, 3, 4, 5, -1, 6, 7, 8, -1, 9, 10, 11);
                x = _mm_shuffle_epi8(x, expand);
                prefix_mask = _mm_set1_epi32((int)0xc0c0f000u);
                required = _mm_set1_epi32((int)0x8080e000u);
            } else {
                prefix_mask = _mm_set1_epi32((int)0xc0c0c0f8u);
                required = _mm_set1_epi32((int)0x808080f0u);
            }
            __m128i legal = _mm_cmpeq_epi32(_mm_and_si128(x, prefix_mask), required);
            __m128i payload = _mm_andnot_si128(prefix_mask, x);
            __m128i pairs = _mm_maddubs_epi16(payload, _mm_set1_epi16(0x0140));
            __m128i value = _mm_madd_epi16(pairs, _mm_set1_epi32(0x00011000));
            if (three) {
                __m128i surrogate = _mm_cmpeq_epi32(_mm_and_si128(value, _mm_set1_epi32(0xf800)),
                                                    _mm_set1_epi32(0xd800));
                legal = _mm_andnot_si128(surrogate, legal);
                legal = _mm_and_si128(legal, _mm_cmpgt_epi32(value, _mm_set1_epi32(0x7ff)));
            } else {
                legal = _mm_and_si128(legal, _mm_cmpgt_epi32(value, _mm_set1_epi32(0xffff)));
                legal = _mm_and_si128(legal, _mm_cmpgt_epi32(_mm_set1_epi32(0x110000), value));
            }
            if (_mm_movemask_epi8(legal) != 0xffff) break;
            _mm_storeu_si128((__m128i *)dest, value);
            dest += 4;
            p += three ? 12 : 16;
        } else {
            break;
        }
    } while (end - p >= 16);
    *cursor = p;
    return dest;
}
#endif

/* Validate and transcode one unescaped UTF-8 span. All continuation bytes,
 * minimal encodings, surrogate code points and the Unicode ceiling are
 * checked before the result can become a Python string. */
static NOINLINE Py_UCS4 *scalar_span(Reader *r, Py_UCS4 *dest, const byte *p, const byte *end) {
    while (p < end) {
        unsigned c = *p;
        if (c < 0x80) {
#ifdef JETJSON_SSE2
            if (end - p >= 16) {
                __m128i x = _mm_loadu_si128((const __m128i *)p);
                if (!_mm_movemask_epi8(x)) {
                    __m128i lo = _mm_unpacklo_epi8(x, _mm_setzero_si128());
                    __m128i hi = _mm_unpackhi_epi8(x, _mm_setzero_si128());
                    _mm_storeu_si128((__m128i *)dest, _mm_unpacklo_epi16(lo, _mm_setzero_si128()));
                    _mm_storeu_si128((__m128i *)(dest + 4),
                                     _mm_unpackhi_epi16(lo, _mm_setzero_si128()));
                    _mm_storeu_si128((__m128i *)(dest + 8),
                                     _mm_unpacklo_epi16(hi, _mm_setzero_si128()));
                    _mm_storeu_si128((__m128i *)(dest + 12),
                                     _mm_unpackhi_epi16(hi, _mm_setzero_si128()));
                    p += 16;
                    dest += 16;
                    continue;
                }
            }
#endif
            ++p;
        } else if (c < 0xe0) {
            if (UNLIKELY(c < 0xc2 || end - p < 2 || (p[1] & 0xc0) != 0x80)) goto invalid;
            c = ((c & 31) << 6) | (p[1] & 63);
            p += 2;
        } else if (c < 0xf0) {
            if (UNLIKELY(end - p < 3 || (p[1] & 0xc0) != 0x80 || (p[2] & 0xc0) != 0x80))
                goto invalid;
            c = ((c & 15) << 12) | ((p[1] & 63) << 6) | (p[2] & 63);
            if (UNLIKELY(c < 0x800 || (c >> 11) == 0x1b)) goto invalid;
            p += 3;
        } else {
            if (UNLIKELY(c > 0xf4 || end - p < 4 || (p[1] & 0xc0) != 0x80 ||
                         (p[2] & 0xc0) != 0x80 || (p[3] & 0xc0) != 0x80))
                goto invalid;
            c = ((c & 7) << 18) | ((p[1] & 63) << 12) | ((p[2] & 63) << 6) | (p[3] & 63);
            if (UNLIKELY(c < 0x10000 || c > 0x10ffff)) goto invalid;
            p += 4;
        }
        *dest++ = c;
    }
    return dest;

invalid:
    fail(r, p, "Invalid UTF-8 in string");
    return NULL;
}

static Py_UCS4 *utf8_span(Reader *r, Py_UCS4 *dest, const byte *p, const byte *end) {
#ifdef JETJSON_X86_DISPATCH
    if (end - p >= 16 && *p >= 128 && __builtin_cpu_supports("ssse3"))
        dest = uniform_utf8(dest, &p, end);
#ifdef JETJSON_VBMI2
    if (end - p >= 32 && __builtin_cpu_supports("bmi2") && __builtin_cpu_supports("avx512vbmi2") &&
        __builtin_cpu_supports("avx512vbmi") && __builtin_cpu_supports("avx512bw") &&
        __builtin_cpu_supports("avx512f") && __builtin_cpu_supports("popcnt"))
        dest = mixed_utf8(dest, &p, end);
#endif
#endif
    return scalar_span(r, dest, p, end);
}

static NOINLINE PyObject *make_utf8(Reader *r, const byte *s, Py_ssize_t len) {
    if ((size_t)len > r->capacity && !reserve_text(r, (size_t)len)) return NULL;
    Py_UCS4 *next = utf8_span(r, r->scratch, s, s + len);
    if (!next) return NULL;
    return PyUnicode_FromKindAndData(PyUnicode_4BYTE_KIND, r->scratch, next - r->scratch);
}

#endif

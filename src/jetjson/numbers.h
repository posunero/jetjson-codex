#ifndef JETJSON_NUMBERS_H
#define JETJSON_NUMBERS_H

#include "common.h"

INLINE int is_digit(byte c) {
    return (unsigned)(c - '0') < 10;
}

/* Parse eight decimal digits in parallel, folding pairs, then groups of four. */
#ifdef JETJSON_WORDS
INLINE uint64_t non_digits(uint64_t x) {
    return ((x - UINT64_C(0x3030303030303030)) | (x + UINT64_C(0x4646464646464646))) &
           UINT64_C(0x8080808080808080);
}

INLINE uint32_t read_eight(uint64_t x) {
    x &= UINT64_C(0x0f0f0f0f0f0f0f0f);
    x = x * 10 + (x >> 8);
    const uint64_t mask = UINT64_C(0x000000ff000000ff);
    uint64_t a = (x & mask) * (UINT64_C(1000000) << 32 | 100);
    uint64_t b = ((x >> 16) & mask) * (UINT64_C(10000) << 32 | 1);
    return (uint32_t)((a + b) >> 32);
}
#endif

/* Unusual numbers and exact rounding boundaries go through CPython's own
 * conversions. Both functions need a zero-terminated string. */
static NOINLINE PyObject *slow_number(Reader *r, const byte *start, const byte *stop,
                                      int floating) {
    size_t n = (size_t)(stop - start);
    char small[128];
    char *text = n < sizeof small ? small : PyMem_Malloc(n + 1);
    if (!text) return PyErr_NoMemory();
    memcpy(text, start, n);
    text[n] = 0;

    PyObject *value;
    if (floating) {
        double v = PyOS_string_to_double(text, NULL, NULL);
        value = v == -1 && PyErr_Occurred() ? NULL : PyFloat_FromDouble(v);
    } else {
        /* Includes the interpreter's configured decimal integer digit limit. */
        value = PyLong_FromString(text, NULL, 10);
    }
    if (text != small) PyMem_Free(text);
    if (!value && PyErr_ExceptionMatches(PyExc_ValueError)) {
        PyErr_Clear();
        return fail(r, start, floating ? "Invalid float" : "Integer exceeds digit limit");
    }
    return value;
}

#if !defined(JETJSON_PORTABLE) && defined(__SIZEOF_INT128__) && DBL_MANT_DIG == 53 &&              \
    DBL_MAX_EXP == 1024
#include "powers.h"

/* Convert m * 10^e to a normal double using only integer operations.
 * x and q have their leading one in bit 63. q rounds the exact scaled power
 * upward by less than 1, so the exact product / 2^64 lies strictly between
 * h-1 and h+1. Only an h exactly on a rounding boundary is ambiguous.
 * The slow path handles these ties, subnormals and extreme exponents. */
INLINE PyObject *decimal(Reader *r, uint64_t m, int e, int negative, const byte *start,
                         const byte *stop) {
    if (!m) return PyFloat_FromDouble(negative ? -0.0 : 0.0);
    if (LIKELY(e >= MIN_DECIMAL_EXP && e <= MAX_DECIMAL_EXP)) {
        int shift = __builtin_clzll(m);
        uint64_t x = m << shift;
        uint64_t q = powers[e - MIN_DECIMAL_EXP];
        uint64_t h = (uint64_t)(((__uint128_t)x * q) >> 64);
        int top = (int)(h >> 63);
        /* floor(e * log2(10)), verified over the table in make_powers.py.
         * Offset before shifting so the operand is always positive. */
        int power = ((e * 217706 + (1200 << 16)) >> 16) - 1200;
        int biased = power + 63 + top - shift + 1023;
        int drop = 10 + top;
        uint64_t half = UINT64_C(1) << (drop - 1);
        if (LIKELY((unsigned)(biased - 1) < 2046 && (h & (half * 2 - 1)) != half)) {
            /* Adding the implicit leading bit also carries into the exponent
             * when the significand rounds up to the next power of two. */
            uint64_t mantissa = ((h >> (drop - 1)) + 1) >> 1;
            uint64_t bits = ((uint64_t)(biased - 1) << 52) + mantissa;
            bits |= (uint64_t)negative << 63;
            double v;
            memcpy(&v, &bits, sizeof v);
            return PyFloat_FromDouble(v);
        }
    }
    return slow_number(r, start, stop, 1);
}
#else
INLINE PyObject *decimal(Reader *r, uint64_t m, int e, int negative, const byte *start,
                         const byte *stop) {
    (void)m;
    (void)e;
    (void)negative;
    return slow_number(r, start, stop, 1);
}
#endif

#ifdef JETJSON_WORDS
static const uint32_t scale[] = {1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000};
#endif

/* p begins with a digit. When a block ends partway through a number, pad
 * the left with zeros and decode it with the same two multiplications. */
INLINE const byte *digits(const byte *p, const byte *end, uint64_t *m) {
    uint64_t v = *m;
#ifdef JETJSON_WORDS
    while (end - p >= 8) {
        uint64_t word = load64(p);
        uint64_t stop = non_digits(word);
        if (stop) {
            unsigned n = (unsigned)__builtin_ctzll(stop) / 8;
            /* A zero-length tail follows a whole number of eight-byte
             * groups. Skip it to keep the shift below the word size. */
            if (n == 0) break;
            *m = v * scale[n] + read_eight(word << (64 - n * 8));
            return p + n;
        }
        v = v * 100000000 + read_eight(word);
        p += 8;
    }
#else
    (void)end;
#endif
    while (is_digit(*p)) v = v * 10 + (*p++ - '0');
    /* The low 64 bits remain useful even when the full integer is wider. */
    *m = v;
    return p;
}

/* Long fractions often occupy two words. Load both while the first is
 * being classified, then resume the general scanner for any further digits.
 * The caller verified the first fractional digit, so the first shift is
 * always below 64. The second word may start with the delimiter. */
INLINE const byte *fraction_digits(const byte *p, const byte *end, uint64_t *m) {
#ifdef JETJSON_WORDS
    if (end - p >= 16) {
        uint64_t a = load64(p), b = load64(p + 8);
        uint64_t stop = non_digits(a);
        if (stop) {
            unsigned n = (unsigned)__builtin_ctzll(stop) / 8;
            *m = *m * scale[n] + read_eight(a << (64 - 8 * n));
            return p + n;
        }
        uint64_t v = *m * 100000000 + read_eight(a);
        stop = non_digits(b);
        if (stop) {
            unsigned n = (unsigned)__builtin_ctzll(stop) / 8;
            *m = n ? v * scale[n] + read_eight(b << (64 - 8 * n)) : v;
            return p + 8 + n;
        }
        *m = v * 100000000 + read_eight(b);
        p += 16;
        if (!is_digit(*p)) return p;
    }
#endif
    return digits(p, end, m);
}

INLINE PyObject *integer(Reader *r, uint64_t m, int negative) {
    if (m >= INT_SLOTS) {
#if LONG_MAX == INT64_MAX
        return PyLong_FromLong(negative ? -(long)m : (long)m);
#else
        return PyLong_FromLongLong(negative ? -(long long)m : (long long)m);
#endif
    }
    if (m < 257 || negative) return PyLong_FromLong(negative ? -(long)m : (long)m);
    PyObject **slot = r->cache->small_ints + m;
    if (*slot) return Py_NewRef(*slot);
    *slot = PyLong_FromLong((long)m);
    return Py_XNewRef(*slot);
}

#if defined(JETJSON_WORDS) && defined(__SIZEOF_INT128__)
/* The caller has already validated all n digits, with n >= 19, and has
 * handled the signed and unsigned 64-bit ranges. The largest magnitudes
 * we accept here are 2^127 for a negative and 2^128 - 1 for a positive.
 * Longer tokens still go through CPython and its decimal digit limit. */
static NOINLINE PyObject *wide_integer(Reader *r, const byte *start, const byte *stop, int negative,
                                       uint64_t low) {
    const byte *p = start + negative;
    Py_ssize_t n = stop - p;
    if (n > 39 || (n == 39 && memcmp(p,
                                     negative ? "170141183460469231731687303715884105728"
                                              : "340282366920938463463374607431768211455",
                                     39) > 0))
        return slow_number(r, start, stop, 0);

    /* Split at 10^19. Reread up to 20 leading digits in chunks. Subtract
     * prefix * 10^19 from the original accumulator modulo 2^64. The exact
     * suffix is below 10^19 < 2^64, so the subtraction recovers it even
     * when both 64-bit words have wrapped. */
    unsigned lead = (unsigned)(n - 19);
    unsigned rem = lead & 7;
    __uint128_t value = rem ? read_eight(load64(p) << (64 - 8 * rem)) : 0;
    if (lead >= 8) value = value * 100000000 + read_eight(load64(p + rem));
    if (lead >= 16) value = value * 100000000 + read_eight(load64(p + rem + 8));
    value *= UINT64_C(10000000000000000000);
    value += low - (uint64_t)value;

#if PY_VERSION_HEX >= 0x030E0000 && PyLong_SHIFT == 30
    /* Every magnitude here needs three, four or five base-2^30 digits.
     * Write directly into the storage owned by CPython's integer writer. */
    Py_ssize_t count = (value >> 120) ? 5 : (value >> 90) ? 4 : 3;
    void *data;
    PyLongWriter *writer = PyLongWriter_Create(negative, count, &data);
    if (!writer) return NULL;
    digit *out = data;
    out[0] = (digit)value & PyLong_MASK;
    out[1] = (digit)(value >> 30) & PyLong_MASK;
    out[2] = (digit)(value >> 60) & PyLong_MASK;
    if (count > 3) out[3] = (digit)(value >> 90) & PyLong_MASK;
    if (count > 4) out[4] = (digit)(value >> 120);
    return PyLongWriter_Finish(writer);
#else
    /* Byte import needs two's complement for negatives. JETJSON_WORDS
     * is enabled only on little-endian systems. */
    if (negative) value = (__uint128_t)0 - value;
#if PY_VERSION_HEX >= 0x030D0000
    if (negative)
        return PyLong_FromNativeBytes(&value, sizeof value, Py_ASNATIVEBYTES_NATIVE_ENDIAN);
    return PyLong_FromUnsignedNativeBytes(&value, sizeof value, Py_ASNATIVEBYTES_NATIVE_ENDIAN);
#else
    return _PyLong_FromByteArray((const unsigned char *)&value, sizeof value, 1, negative);
#endif
#endif
}
#endif

INLINE PyObject *read_number(Reader *r, const byte **cursor) {
    const byte *start = *cursor;
    int negative = *start == '-';
    const byte *whole = start + negative;
    const byte *p = whole;
    if (UNLIKELY(!is_digit(*p))) return fail(r, p, "Expected a digit");
    uint64_t m = *p++ - '0';
    if (is_digit(*p)) {
        if (UNLIKELY(!m)) return fail(r, p, "Leading zero in number");
        if (!is_digit(p[1])) {
            m = m * 10 + (*p++ - '0');
        } else {
            m = 0;
            p = digits(whole, r->end, &m);
        }
    }
    Py_ssize_t total = p - whole;
    Py_ssize_t fraction = 0;
    if (*p == '.') {
        const byte *f = ++p;
        if (UNLIKELY(!is_digit(*f))) return fail(r, p, "Expected fractional digits");
        p = fraction_digits(f, r->end, &m);
        fraction = p - f;
        total += fraction;
    } else if ((*p | 32) != 'e') {
        *cursor = p;
        if (LIKELY(total < 19)) return integer(r, m, negative);
        if (total == 19) {
            if (!negative) return PyLong_FromUnsignedLongLong(m);
            if (m <= INT64_MAX) return PyLong_FromLongLong(-(long long)m);
            if (m == UINT64_C(9223372036854775808)) return PyLong_FromLongLong(INT64_MIN);
        }
        /* The accumulator is unsigned. For 20 digits, check the original
         * spelling against UINT64_MAX before using a possibly wrapped m. */
        if (total == 20 && !negative && memcmp(whole, "18446744073709551615", 20) <= 0)
            return PyLong_FromUnsignedLongLong(m);
#if defined(JETJSON_WORDS) && defined(__SIZEOF_INT128__)
        return wide_integer(r, start, p, negative, m);
#else
        return slow_number(r, start, p, 0);
#endif
    }

    int exponent = 0;
    if ((*p | 32) == 'e') {
        ++p;
        int minus = *p == '-';
        if (minus || *p == '+') ++p;
        if (UNLIKELY(!is_digit(*p))) return fail(r, p, "Expected exponent digits");
        do {
            if (exponent < 10000) exponent = exponent * 10 + (*p - '0');
            ++p;
        } while (is_digit(*p));
        if (minus) exponent = -exponent;
    }
    *cursor = p;
    if (UNLIKELY(total > 19)) {
        /* Leading fractional zeros consume no significand bits. Keep
         * the fraction well below the exponent cap, so cancellation
         * with a very large exponent always uses the exact fallback. */
        if (*whole != '0' || !fraction || fraction > 768) return slow_number(r, start, p, 1);
        const byte *z = whole + 2;
        while (*z == '0') ++z;
        if (total - (z - whole - 1) > 19) return slow_number(r, start, p, 1);
    }
    exponent -= (int)fraction;
    /* Up to 15 decimal digits and powers up to 10^22 are exactly
     * representable. The sign bit preserves negative zero. */
    static const double divisor[] = {1e0,  1e1,  1e2,  1e3,  1e4,  1e5,  1e6,  1e7,
                                     1e8,  1e9,  1e10, 1e11, 1e12, 1e13, 1e14, 1e15,
                                     1e16, 1e17, 1e18, 1e19, 1e20, 1e21, 1e22};
    if (total <= 15 && (unsigned)-exponent <= 22) {
        double v = (double)(int64_t)m / divisor[-exponent];
        uint64_t bits;
        memcpy(&bits, &v, sizeof bits);
        bits |= (uint64_t)negative << 63;
        memcpy(&v, &bits, sizeof v);
        return PyFloat_FromDouble(v);
    }
    return decimal(r, m, exponent, negative, start, p);
}

#endif

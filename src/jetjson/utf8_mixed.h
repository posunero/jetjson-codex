#ifndef JETJSON_UTF8_MIXED_H
#define JETJSON_UTF8_MIXED_H

#if defined(JETJSON_X86_DISPATCH) && !defined(JETJSON_NO_AVX512) &&                                \
    ((defined(__GNUC__) && __GNUC__ >= 10) || (defined(__clang__) && __clang_major__ >= 12))
#define JETJSON_VBMI2 1

/* Clang 18 through 21 distinguish 512-bit EVEX instructions from AVX-512
 * support in functions that override a baseline architecture. */
#if defined(__clang__) && __clang_major__ >= 18 && __clang_major__ <= 21
#define JETJSON_MIXED_TARGET "avx512f,avx512bw,avx512vbmi,avx512vbmi2,bmi2,evex512"
#else
#define JETJSON_MIXED_TARGET "avx512f,avx512bw,avx512vbmi,avx512vbmi2,bmi2"
#endif

/* Decode sixteen mixed-width UTF-8 sequences at a time. Each call site
 * reserves at least one Py_UCS4 per input byte. Failed blocks go through
 * the scalar path, which identifies the exact position of a bad sequence. */
__attribute__((target(JETJSON_MIXED_TARGET))) static Py_UCS4 *
mixed_utf8(Py_UCS4 *dest, const byte **cursor, const byte *end) {
    const byte *p = *cursor;
    const __m512i seq = _mm512_set_epi64(
        0x3f3e3d3c3b3a3938LL, 0x3736353433323130LL, 0x2f2e2d2c2b2a2928LL, 0x2726252423222120LL,
        0x1f1e1d1c1b1a1918LL, 0x1716151413121110LL, 0x0f0e0d0c0b0a0908LL, 0x0706050403020100LL);
    /* Replicate offsets 1..16 across four bytes per output lane. */
    const __m512i ends =
        _mm512_set_epi32(0x10101010, 0x0f0f0f0f, 0x0e0e0e0e, 0x0d0d0d0d, 0x0c0c0c0c, 0x0b0b0b0b,
                         0x0a0a0a0a, 0x09090909, 0x08080808, 0x07070707, 0x06060606, 0x05050505,
                         0x04040404, 0x03030303, 0x02020202, 0x01010101);

    /* Indexed by width. For a three-byte sequence, for example, the low
     * byte is ignored, then we need 1110xxxx, 10yyyyyy, 10zzzzzz. */
    const __m512i mask = _mm512_setr_epi32(0, (int)0x80000000u, (int)0xc0e00000u, (int)0xc0c0f000u,
                                           (int)0xc0c0c0f8u, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    const __m512i pattern = _mm512_setr_epi32(0, 0, (int)0x80c00000u, (int)0x8080e000u,
                                              (int)0x808080f0u, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    const __m512i payload = _mm512_setr_epi32(0, 0x7f000000, 0x3f1f0000, 0x3f3f0f00, 0x3f3f3f07, 0,
                                              0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    const __m512i minimum =
        _mm512_setr_epi32(0, 0, 0x80, 0x800, 0x10000, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);

    while (end - p >= 16) {
        size_t left = (size_t)(end - p);
        uint64_t valid = left >= 64 ? UINT64_MAX : (UINT64_C(1) << left) - 1;
        __m512i x = _mm512_maskz_loadu_epi8(valid, p);

        uint64_t hi = _mm512_movepi8_mask(x) | ~valid;
        if (!(hi & 0xffff)) {
            _mm512_storeu_si512(dest, _mm512_cvtepu8_epi32(_mm512_castsi512_si128(x)));
            dest += 16;
            p += 16;
            if (!(hi & UINT32_MAX)) {
                _mm512_storeu_si512(dest, _mm512_cvtepu8_epi32(_mm512_extracti32x4_epi32(x, 1)));
                dest += 16;
                p += 16;
                if (!hi) {
                    _mm512_storeu_si512(dest,
                                        _mm512_cvtepu8_epi32(_mm512_extracti32x4_epi32(x, 2)));
                    _mm512_storeu_si512(dest + 16,
                                        _mm512_cvtepu8_epi32(_mm512_extracti32x4_epi32(x, 3)));
                    dest += 32;
                    p += 32;
                }
            }
            continue;
        }
        /* Candidate starts are all bytes outside 0x80..0xbf. Compress
         * their positions and subtract neighbors to get candidate widths.
         * The seventeenth start marks how far we can advance. */
        uint64_t starts = _mm512_cmpge_epi8_mask(x, _mm512_set1_epi8(-64));
        __m512i offsets = _mm512_maskz_compress_epi8(starts, seq);
        __m128i first = _mm512_castsi512_si128(offsets);
        __m128i next = _mm_alignr_epi8(_mm512_extracti32x4_epi32(offsets, 1), first, 1);
        uint64_t stop = _pdep_u64(UINT64_C(1) << 16, starts);
        if (UNLIKELY(!(starts & 1) || !stop)) break;
        unsigned advance = __builtin_ctzll(stop);
        __m512i widths = _mm512_cvtepu8_epi32(_mm_sub_epi8(next, first));
        /* Right-align each input sequence in a 32-bit lane. Shuffled
         * bytes to its left are ignored by both the prefix and data masks.
         * Combine six-bit digits in pairs, then combine each pair of pairs. */
        __m512i index = _mm512_permutexvar_epi8(ends, offsets);
        index = _mm512_sub_epi8(index, _mm512_set1_epi32(0x01020304));
        __m512i groups = _mm512_permutexvar_epi8(index, x);
        __m512i prefix = _mm512_and_si512(groups, _mm512_permutexvar_epi32(widths, mask));
        __m512i bits = _mm512_and_si512(groups, _mm512_permutexvar_epi32(widths, payload));
        __m512i pairs = _mm512_maddubs_epi16(bits, _mm512_set1_epi16(0x0140));
        __m512i values = _mm512_madd_epi16(pairs, _mm512_set1_epi32(0x00011000));

        /* Reject bad widths, wrong prefixes, overlong encodings, values
         * above U+10FFFF and UTF-16 surrogate code points. */
        __mmask16 shape = _mm512_cmple_epi32_mask(widths, _mm512_set1_epi32(4));
        shape =
            _mm512_mask_cmpeq_epi32_mask(shape, prefix, _mm512_permutexvar_epi32(widths, pattern));
        __mmask16 canonical =
            _mm512_cmpge_epi32_mask(values, _mm512_permutexvar_epi32(widths, minimum));
        canonical = _mm512_mask_cmplt_epi32_mask(canonical, values, _mm512_set1_epi32(0x110000));
        shape = _mm512_mask_cmpneq_epi32_mask(
            shape, _mm512_and_si512(values, _mm512_set1_epi32(~0x7ff)), _mm512_set1_epi32(0xd800));
        if (UNLIKELY((shape & canonical) != 0xffff)) break;
        _mm512_storeu_si512(dest, values);
        /* The masked load fills missing lanes with ASCII NUL. Discard
         * any padding in the last store. The loop requires 16 free slots. */
        if (advance > left) {
            dest += __builtin_popcountll(starts & valid);
            p = end;
            break;
        }
        dest += 16;
        p += advance;
    }
    *cursor = p;
    return dest;
}
#endif

#endif

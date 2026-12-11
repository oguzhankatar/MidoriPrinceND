"""Vectorized (numpy) round-reduced lightweight block ciphers for neural distinguisher experiments.

Each cipher exposes:
    WORD (bits), BLOCK_WORDS, KEY_WORDS, ROUNDS (full)
    expand_key(key_words: tuple of arrays, nr) -> list of round-key arrays
    encrypt(pt_words: tuple of arrays, round_keys) -> tuple of arrays
Words are numpy uint arrays (vectorized over samples). Key words are given most-significant first,
as in the designers' test vectors.
"""
import numpy as np


class Speck32_64:
    """Speck32/64 (Beaulieu et al., 2013): 16-bit words, alpha=7, beta=2, 22 rounds."""
    WORD, BLOCK_WORDS, KEY_WORDS, ROUNDS, ALPHA, BETA = 16, 2, 4, 22, 7, 2
    MASK = 0xFFFF
    DT = np.uint16

    @classmethod
    def rol(cls, x, k): return ((x << k) | (x >> (cls.WORD - k))) & cls.MASK
    @classmethod
    def ror(cls, x, k): return ((x >> k) | (x << (cls.WORD - k))) & cls.MASK

    @classmethod
    def round(cls, x, y, k):
        x = (cls.ror(x, cls.ALPHA) + y) & cls.MASK
        x = x ^ k
        y = cls.rol(y, cls.BETA) ^ x
        return x, y

    @classmethod
    def expand_key(cls, key, nr):
        # key = (k3, k2, k1, k0) most-significant first; k0 is the first round key
        k = [np.asarray(w, dtype=np.uint32) for w in key]
        ks = [k[-1]]
        l = list(reversed(k[:-1]))  # l0, l1, l2
        for i in range(nr - 1):
            li, ki = cls.round(l[i], ks[i], np.uint32(i))
            l.append(li); ks.append(ki)
        return [x.astype(np.uint32) for x in ks]

    @classmethod
    def encrypt(cls, pt, ks):
        x, y = (np.asarray(w, dtype=np.uint32) for w in pt)
        for k in ks:
            x, y = cls.round(x, y, k)
        return x, y


class Simon32_64:
    """Simon32/64 (Beaulieu et al., 2013): 16-bit words, 32 rounds, z0 sequence, m=4."""
    WORD, BLOCK_WORDS, KEY_WORDS, ROUNDS = 16, 2, 4, 32
    MASK = 0xFFFF
    Z0 = 0b11111010001001010110000111001101111101000100101011000011100110
    C = 0xFFFC  # 2^n - 4

    @classmethod
    def rol(cls, x, k): return ((x << k) | (x >> (cls.WORD - k))) & cls.MASK
    @classmethod
    def ror(cls, x, k): return ((x >> k) | (x << (cls.WORD - k))) & cls.MASK

    @classmethod
    def f(cls, x): return (cls.rol(x, 1) & cls.rol(x, 8)) ^ cls.rol(x, 2)

    @classmethod
    def expand_key(cls, key, nr):
        k = [np.asarray(w, dtype=np.uint32) for w in reversed(key)]  # k0..k3
        z = [(cls.Z0 >> (61 - i)) & 1 for i in range(62)]
        for i in range(4, nr):
            tmp = cls.ror(k[i - 1], 3) ^ k[i - 3]
            tmp = tmp ^ cls.ror(tmp, 1)
            k.append((cls.C ^ z[(i - 4) % 62] ^ k[i - 4] ^ tmp) & cls.MASK)
        return k[:nr]

    @classmethod
    def encrypt(cls, pt, ks):
        x, y = (np.asarray(w, dtype=np.uint32) for w in pt)
        for k in ks:
            x, y = y ^ cls.f(x) ^ k, x
        return x, y


from .midori import Midori64  # noqa: E402
from .prince import Prince, PrinceForwardOnly  # noqa: E402

CIPHERS = {"speck32_64": Speck32_64, "simon32_64": Simon32_64, "midori64": Midori64, "prince": Prince,
           "prince_fwd_bspm": PrinceForwardOnly}

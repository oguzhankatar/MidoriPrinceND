"""Gohr-style real-vs-random ciphertext-pair data (CRYPTO 2019, doi:10.1007/978-3-030-26951-7_6).

label 1: (P0, P0 xor delta) encrypted under the same random key
label 0: (P0, random P1) encrypted under the same random key
Representations (`rep`):
  "pair"      : [C0 words, C1 words]                 (Gohr 2019; default)
  "pair_diff" : [C0 words, C1 words, C0^C1 words]    (as in the code of Liu et al., IEICE 2026)
  "diff"      : [C0^C1 words]                        (ciphertext difference only, as in Kumar & Putcha BSPM 2026)
  "pair_swap" : as "pair" with the two 32-bit words of each ciphertext in reversed order (input-layout control)
  "pair_x13"  : as "pair" with the low 16-bit halves of the two 32-bit words exchanged, so that the words hold columns
                (0, 3) and (2, 1) of the Midori64 state instead of (0, 1) and (2, 3) (input-layout control)
Output X: uint8 bit matrix (n, n_words*WORD), MSB first within each word.
Every call draws fresh keys/plaintexts from the given RNG, so separate seeds give independent test sets.
"""
import numpy as np

REPS = ("pair", "pair_diff", "diff", "pair_swap", "pair_x13")


def n_words(cipher, rep):
    return {"pair": 2, "pair_diff": 3, "diff": 1, "pair_swap": 2, "pair_x13": 2}[rep] * cipher.BLOCK_WORDS


def to_bits(words, w):
    cols = []
    for x in words:
        x = np.asarray(x).astype(np.uint64)
        for b in range(w - 1, -1, -1):
            cols.append(((x >> np.uint64(b)) & np.uint64(1)).astype(np.uint8))
    return np.stack(cols, axis=1)


def make_dataset(cipher, n, nr, delta=(0x0040, 0x0000), seed=0, rep="pair", labels=None):
    rng = np.random.default_rng(seed)
    W, mask = cipher.WORD, (1 << cipher.WORD) - 1
    dt = np.uint64 if W > 16 else np.uint32
    y = rng.integers(0, 2, n, dtype=np.uint8) if labels is None else np.asarray(labels, dtype=np.uint8)
    keys = tuple(rng.integers(0, mask + 1, n, dtype=dt) for _ in range(cipher.KEY_WORDS))
    p0 = tuple(rng.integers(0, mask + 1, n, dtype=dt) for _ in range(cipher.BLOCK_WORDS))
    p1 = tuple(p ^ dt(d) for p, d in zip(p0, delta))
    rnd = tuple(rng.integers(0, mask + 1, n, dtype=dt) for _ in range(cipher.BLOCK_WORDS))
    p1 = tuple(np.where(y == 1, a, b) for a, b in zip(p1, rnd))
    ks = cipher.expand_key(keys, nr)
    c0 = list(cipher.encrypt(p0, ks))
    c1 = list(cipher.encrypt(p1, ks))
    d = [a ^ b for a, b in zip(c0, c1)]
    def x13(c):
        assert len(c) == 2 and W == 32
        lo = dt(0xFFFF); hi = dt(0xFFFF0000)
        return [(c[0] & hi) | (c[1] & lo), (c[1] & hi) | (c[0] & lo)]
    words = {"pair": c0 + c1, "pair_diff": c0 + c1 + d, "diff": d, "pair_swap": c0[::-1] + c1[::-1],
             "pair_x13": (x13(c0) + x13(c1)) if rep == "pair_x13" else None}[rep]
    return to_bits(words, W), y

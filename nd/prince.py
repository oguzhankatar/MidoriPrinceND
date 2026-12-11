"""PRINCE (Borghoff et al., ASIACRYPT 2012), vectorized over samples with numpy uint64.

State: 64-bit, 16 nibbles; nibble 0 = most significant (as in the spec's hex strings).
Core: k1 ^ RC0 -> 5 forward rounds (S, M, RC, k1) -> middle (S, M', S^-1) -> 5 backward rounds -> ^ RC11 ^ k1.
Whitening: k0 before, k0' after, with k0' = (k0 >>> 1) ^ (k0 >> 63).
Round constants are the hex digits of pi; RC_i ^ RC_{11-i} = alpha.

Round-reduced variant for distinguishers (common in the literature, e.g. 'r rounds' = r applications of
S-box layers): we expose `encrypt_rounds(pt, k0, k1, nf, nb)` with nf forward and nb backward rounds
around the middle layer. Full PRINCE: nf = nb = 5.
"""
import numpy as np

SBOX = np.array([0xB, 0xF, 0x3, 0x2, 0xA, 0xC, 0x9, 0x1, 0x6, 0x7, 0x8, 0x0, 0xE, 0x5, 0xD, 0x4], dtype=np.uint64)
SBOX_INV = np.argsort(SBOX).astype(np.uint64)
RC = [0x0000000000000000, 0x13198a2e03707344, 0xa4093822299f31d0, 0x082efa98ec4e6c89,
      0x452821e638d01377, 0xbe5466cf34e90c6c, 0x7ef84f78fd955cb1, 0x85840851f1ac43aa,
      0xc882d32f25323c54, 0x64a51195e0e3610d, 0xd3b5a399ca0c2399, 0xc0ac29b7c97c50dd]
ALPHA = 0xc0ac29b7c97c50dd
assert all(RC[i] ^ RC[11 - i] == ALPHA for i in range(12))
M64 = (1 << 64) - 1


def _sub(x, box):
    out = np.zeros_like(x)
    for i in range(16):
        sh = np.uint64(4 * i)
        out |= box[(x >> sh) & np.uint64(0xF)] << sh
    return out


# ---- M' layer: block-diagonal of M^(0), M^(1), M^(1), M^(0) (each 16x16 over GF(2)) ----
def _mhat(order):
    """Build 16x16 bit matrix from 4x4 blocks M0..M3 arranged per the spec.
    M0 = diag(0,1,1,1), M1 = diag(1,0,1,1), M2 = diag(1,1,0,1), M3 = diag(1,1,1,0)."""
    Ms = [np.diag([0, 1, 1, 1]), np.diag([1, 0, 1, 1]), np.diag([1, 1, 0, 1]), np.diag([1, 1, 1, 0])]
    big = np.zeros((16, 16), dtype=np.uint8)
    for r in range(4):
        for c in range(4):
            big[4 * r:4 * r + 4, 4 * c:4 * c + 4] = Ms[order[r][c]]
    return big

MHAT0 = _mhat([[0, 1, 2, 3], [1, 2, 3, 0], [2, 3, 0, 1], [3, 0, 1, 2]])
MHAT1 = _mhat([[1, 2, 3, 0], [2, 3, 0, 1], [3, 0, 1, 2], [0, 1, 2, 3]])
MPRIME = np.zeros((64, 64), dtype=np.uint8)
for b, Mh in enumerate([MHAT0, MHAT1, MHAT1, MHAT0]):
    MPRIME[16 * b:16 * b + 16, 16 * b:16 * b + 16] = Mh


def _bits(x):  # (n,) uint64 -> (n,64) uint8, index 0 = MSB
    return ((x[:, None] >> np.arange(63, -1, -1, dtype=np.uint64)) & np.uint64(1)).astype(np.uint8)


def _from_bits(b):
    w = (np.uint64(1) << np.arange(63, -1, -1, dtype=np.uint64))
    return (b.astype(np.uint64) * w).sum(axis=1).astype(np.uint64)


def mprime(x):
    return _from_bits((_bits(x) @ MPRIME.T) & 1)


# ShiftRows on nibbles: state nibbles n0..n15 (n0 = MSB) laid out column-wise like AES:
# column c = (n_{4c}, n_{4c+1}, n_{4c+2}, n_{4c+3}); row r shifted left by r.
SR = [0, 5, 10, 15, 4, 9, 14, 3, 8, 13, 2, 7, 12, 1, 6, 11]
SR_INV = list(np.argsort(SR))


def _perm_nibbles(x, perm):
    out = np.zeros_like(x)
    for dst, src in enumerate(perm):
        v = (x >> np.uint64(60 - 4 * src)) & np.uint64(0xF)
        out |= v << np.uint64(60 - 4 * dst)
    return out


def m_layer(x): return _perm_nibbles(mprime(x), SR)
def m_inv_layer(x): return mprime(_perm_nibbles(x, SR_INV))  # M' is an involution


def encrypt_rounds(pt, k0, k1, nf=5, nb=5):
    pt, k0, k1 = (np.asarray(v, dtype=np.uint64) for v in (pt, k0, k1))
    k0p = ((k0 >> np.uint64(1)) | (k0 << np.uint64(63))) ^ (k0 >> np.uint64(63))
    s = pt ^ k0 ^ k1 ^ np.uint64(RC[0])
    for i in range(1, nf + 1):
        s = _sub(s, SBOX); s = m_layer(s); s ^= np.uint64(RC[i]) ^ k1
    s = _sub(s, SBOX); s = mprime(s); s = _sub(s, SBOX_INV)
    for i in range(11 - nb, 11):
        s ^= k1 ^ np.uint64(RC[i]); s = m_inv_layer(s); s = _sub(s, SBOX_INV)
    s ^= np.uint64(RC[11]) ^ k1
    return s ^ k0p


class PrinceForwardOnly:
    """NOT PRINCE as specified by its designers. Reproduction of the round definition printed in
    Kumar & Putcha (Bol. Soc. Paran. Mat. 2026, p. 4): X0 = P ^ K0; X_{i+1} = M(S(X_i ^ RC_i)) ^ K1, forward rounds only
    (no middle layer, no backward rounds, no output whitening). Used only to test whether their reported accuracies
    are reproducible under their own definition. M = ShiftRows o M' (our m_layer). RC_i taken as RC[i] (i = 0..)."""
    WORD, BLOCK_WORDS, KEY_WORDS, ROUNDS = 32, 2, 4, 12

    @classmethod
    def expand_key(cls, key, nr):
        k = [np.asarray(w, dtype=np.uint64) for w in key]
        return ((k[0] << np.uint64(32)) | k[1], (k[2] << np.uint64(32)) | k[3], nr)

    @classmethod
    def encrypt(cls, pt, ks):
        k0, k1, nr = ks
        x = (np.asarray(pt[0], dtype=np.uint64) << np.uint64(32)) | np.asarray(pt[1], dtype=np.uint64)
        x = x ^ k0
        for i in range(nr):
            x = m_layer(_sub(x ^ np.uint64(RC[i % 12]), SBOX)) ^ k1
        return (x >> np.uint64(32)) & np.uint64(0xFFFFFFFF), x & np.uint64(0xFFFFFFFF)


class Prince:
    """Adapter to the generic interface used by nd.data (two 32-bit words per block, 4 x 32-bit key words).
    `rounds` r maps to (nf, nb) = (ceil((r-2)/2), floor((r-2)/2))... see split_rounds()."""
    WORD, BLOCK_WORDS, KEY_WORDS, ROUNDS = 32, 2, 4, 12

    @staticmethod
    def split_rounds(r):
        # r = number of S-box layers = nf + 2 (middle has two) + nb; full PRINCE r = 12
        inner = r - 2
        return (inner + 1) // 2, inner // 2

    @classmethod
    def expand_key(cls, key, nr):
        k = [np.asarray(w, dtype=np.uint64) for w in key]
        k0 = (k[0] << np.uint64(32)) | k[1]; k1 = (k[2] << np.uint64(32)) | k[3]
        return (k0, k1, nr)

    @classmethod
    def encrypt(cls, pt, ks):
        k0, k1, nr = ks
        x = (np.asarray(pt[0], dtype=np.uint64) << np.uint64(32)) | np.asarray(pt[1], dtype=np.uint64)
        nf, nb = cls.split_rounds(nr)
        c = encrypt_rounds(x, k0, k1, nf, nb)
        return (c >> np.uint64(32)) & np.uint64(0xFFFFFFFF), c & np.uint64(0xFFFFFFFF)

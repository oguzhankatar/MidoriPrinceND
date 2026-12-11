"""Midori64 (Banik et al., ASIACRYPT 2015), vectorized over samples with numpy uint64.

Spec details cross-checked against Gérault & Lafourcade, 'Related-Key Cryptanalysis of Midori' (Sec. 2, Fig. 1-2):
  state cells s0..s15 laid out column-wise in a 4x4 matrix; s0 = most significant nibble of the 64-bit block
  SubCell: Sb0 = c a d 3 e b f 7 8 9 1 5 0 2 4 6
  ShuffleCell: (s0,s10,s5,s15,s14,s4,s11,s1,s9,s3,s12,s6,s7,s13,s2,s8)
  MixColumn: each column multiplied by [[0,1,1,1],[1,0,1,1],[1,1,0,1],[1,1,1,0]]
  Encryption: KeyAdd(WK); (R-1) x [SubCell, ShuffleCell, MixColumn, KeyAdd(RK_i)]; SubCell; KeyAdd(WK); R=16
  WK = K0 ^ K1, RK_i = K_(i mod 2) ^ alpha_i
Round constants alpha_i: 16-bit words of the hexadecimal fraction of pi (243F 6A88 85A3 ...), written row-wise
into a 4x4 binary matrix and added to the LSB of each cell. Confirmed by reproducing the designers' test vectors
(tests/test_midori.py).

Round-reduced variant: `rounds = r` means r-1 full rounds followed by the final SubCell + WK (full Midori64: r=16).
"""
import numpy as np

SB = np.array([0xc, 0xa, 0xd, 0x3, 0xe, 0xb, 0xf, 0x7, 0x8, 0x9, 0x1, 0x5, 0x0, 0x2, 0x4, 0x6], dtype=np.uint64)
SHUF = [0, 10, 5, 15, 14, 4, 11, 1, 9, 3, 12, 6, 7, 13, 2, 8]
PI_WORDS = [0x243F, 0x6A88, 0x85A3, 0x08D3, 0x1319, 0x8A2E, 0x0370, 0x7344,
            0xA409, 0x3822, 0x299F, 0x31D0, 0x082E, 0xFA98, 0xEC4E]


def _alpha64(w):
    """Spread 16 constant bits to the LSB of each nibble. The 16 bits (MSB first) fill the 4x4 constant matrix
    ROW-wise, while state cells are numbered COLUMN-wise: bit j -> row j//4, col j%4 -> cell s_(4*col+row).
    This convention reproduces both designer test vectors (verified with scripts/midori_variants.py)."""
    v = 0
    for j in range(16):
        if (w >> (15 - j)) & 1:
            cell = 4 * (j % 4) + j // 4
            v |= 1 << (60 - 4 * cell)
    return np.uint64(v)

ALPHA = [_alpha64(w) for w in PI_WORDS]
F = np.uint64(0xF)


def _cell(x, j): return (x >> np.uint64(60 - 4 * j)) & F
def _put(v, j): return v << np.uint64(60 - 4 * j)


def sub_cell(x):
    out = np.zeros_like(x)
    for j in range(16):
        out |= _put(SB[_cell(x, j)], j)
    return out


def shuffle_cell(x):
    out = np.zeros_like(x)
    for dst, src in enumerate(SHUF):
        out |= _put(_cell(x, src), dst)
    return out


def mix_column(x):
    out = np.zeros_like(x)
    for c in range(4):
        a = [_cell(x, 4 * c + i) for i in range(4)]
        t = a[0] ^ a[1] ^ a[2] ^ a[3]
        for i in range(4):
            out |= _put(t ^ a[i], 4 * c + i)
    return out


def encrypt_rounds(pt, k0, k1, r=16):
    s = np.asarray(pt, dtype=np.uint64); k0 = np.asarray(k0, dtype=np.uint64); k1 = np.asarray(k1, dtype=np.uint64)
    wk = k0 ^ k1
    s = s ^ wk
    for i in range(r - 1):
        s = mix_column(shuffle_cell(sub_cell(s)))
        s = s ^ (k0 if i % 2 == 0 else k1) ^ ALPHA[i]
    s = sub_cell(s)
    return s ^ wk


class Midori64:
    """Adapter to nd.data's generic interface: block = 2 x 32-bit words, key = 4 x 32-bit words (K0 = first 64 bits)."""
    WORD, BLOCK_WORDS, KEY_WORDS, ROUNDS = 32, 2, 4, 16

    @classmethod
    def expand_key(cls, key, nr):
        k = [np.asarray(w, dtype=np.uint64) for w in key]
        return ((k[0] << np.uint64(32)) | k[1], (k[2] << np.uint64(32)) | k[3], nr)

    @classmethod
    def encrypt(cls, pt, ks):
        k0, k1, nr = ks
        x = (np.asarray(pt[0], dtype=np.uint64) << np.uint64(32)) | np.asarray(pt[1], dtype=np.uint64)
        c = encrypt_rounds(x, k0, k1, nr)
        return (c >> np.uint64(32)) & np.uint64(0xFFFFFFFF), c & np.uint64(0xFFFFFFFF)

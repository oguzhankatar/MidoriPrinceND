"""Try plausible conventions for Midori64 round-constant placement / key split against the test vectors.
Usage: python -I scripts/midori_variants.py ."""
import sys, pathlib, itertools
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve()))
import numpy as np
import nd.midori as M

VEC = [("00000000000000000000000000000000", 0x0000000000000000, 0x3c9cceda2bbd449a),
       ("687ded3b3c85b3f35b1009863e2a8cbf", 0x42c20fd3b586879e, 0x66bcdc6270d901cd)]
a = lambda v: np.array([v], dtype=np.uint64)

def alpha_variant(w, layout, bitorder):
    v = 0
    for j in range(16):
        bit = (w >> (15 - j)) & 1 if bitorder == "msb" else (w >> j) & 1
        cell = j if layout == "col" else (4 * (j % 4) + j // 4)
        if bit: v |= 1 << (60 - 4 * cell)
    return np.uint64(v)

found = False
for layout, bitorder, swapk, shuf_inv in itertools.product(["col", "row"], ["msb", "lsb"], [False, True], [False, True]):
    M.ALPHA = [alpha_variant(w, layout, bitorder) for w in M.PI_WORDS]
    M.SHUF = list(np.argsort([0, 10, 5, 15, 14, 4, 11, 1, 9, 3, 12, 6, 7, 13, 2, 8])) if shuf_inv else [0, 10, 5, 15, 14, 4, 11, 1, 9, 3, 12, 6, 7, 13, 2, 8]
    res = []
    for k, p, c in VEC:
        k0, k1 = int(k[:16], 16), int(k[16:], 16)
        if swapk: k0, k1 = k1, k0
        res.append(int(M.encrypt_rounds(a(p), a(k0), a(k1), 16)[0]) == c)
    print(layout, bitorder, "swapK" if swapk else "-", "shufInv" if shuf_inv else "-", res)
    found |= all(res)
print("MATCH FOUND" if found else "no match")

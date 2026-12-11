"""Midori64 test vectors (Banik et al., ASIACRYPT 2015, Appendix). Run: python -I tests/test_midori.py <project_root>"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve()))
import numpy as np
from nd.midori import encrypt_rounds

VEC = [  # key (128-bit hex), plaintext, ciphertext
    ("00000000000000000000000000000000", 0x0000000000000000, 0x3c9cceda2bbd449a),
    ("687ded3b3c85b3f35b1009863e2a8cbf", 0x42c20fd3b586879e, 0x66bcdc6270d901cd),
]
ok = True
for k, p, c in VEC:
    k0, k1 = int(k[:16], 16), int(k[16:], 16)
    a = lambda v: np.array([v], dtype=np.uint64)
    got = int(encrypt_rounds(a(p), a(k0), a(k1), 16)[0])
    r = got == c; ok &= r
    print(f"K={k} P={p:016x} -> {got:016x} expected {c:016x} {'OK' if r else 'FAIL'}")
sys.exit(0 if ok else 1)

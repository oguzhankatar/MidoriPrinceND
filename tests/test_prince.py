"""PRINCE test vectors (Borghoff et al., ASIACRYPT 2012, Appendix A). Run: python -I tests/test_prince.py <project_root>"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve()))
import numpy as np
from nd.prince import encrypt_rounds

VEC = [  # plaintext, k0, k1, ciphertext
    (0x0000000000000000, 0x0000000000000000, 0x0000000000000000, 0x818665aa0d02dfda),
    (0xffffffffffffffff, 0x0000000000000000, 0x0000000000000000, 0x604ae6ca03c20ada),
    (0x0000000000000000, 0xffffffffffffffff, 0x0000000000000000, 0x9fb51935fc3df524),
    (0x0000000000000000, 0x0000000000000000, 0xffffffffffffffff, 0x78a54cbe737bb7ef),
    (0x0123456789abcdef, 0x0000000000000000, 0xfedcba9876543210, 0xae25ad3ca8fa9ccf),
]
ok = True
for p, k0, k1, c in VEC:
    got = int(encrypt_rounds(np.array([p], dtype=np.uint64), np.array([k0], dtype=np.uint64), np.array([k1], dtype=np.uint64))[0])
    r = got == c; ok &= r
    print(f"P={p:016x} k0={k0:016x} k1={k1:016x} -> {got:016x} expected {c:016x} {'OK' if r else 'FAIL'}")
sys.exit(0 if ok else 1)

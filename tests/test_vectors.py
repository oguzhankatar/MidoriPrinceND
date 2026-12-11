"""Official test vectors from 'The SIMON and SPECK Families of Lightweight Block Ciphers' (Beaulieu et al., IACR ePrint 2013/404).
Run: python -I tests/test_vectors.py <project_root>"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve()))
import numpy as np
from nd.ciphers import Speck32_64, Simon32_64

def check(c, key, pt, ct):
    ks = c.expand_key(tuple(np.array([k]) for k in key), c.ROUNDS)
    out = c.encrypt(tuple(np.array([p]) for p in pt), ks)
    got = tuple(int(o[0]) for o in out)
    ok = got == ct
    print(f"{c.__name__:12s} expected {[hex(x) for x in ct]} got {[hex(x) for x in got]} -> {'OK' if ok else 'FAIL'}")
    return ok

r1 = check(Speck32_64, (0x1918, 0x1110, 0x0908, 0x0100), (0x6574, 0x694c), (0xa868, 0x42f2))
r2 = check(Simon32_64, (0x1918, 0x1110, 0x0908, 0x0100), (0x6565, 0x6877), (0xc69b, 0xe9bb))
sys.exit(0 if (r1 and r2) else 1)

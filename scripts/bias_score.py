"""Bellini et al. (ToSC 2023, Def. 2) bias score for ranking input differences:
    b_t(delta) = (1/n) * sum_j | 0.5 - mean_i (E_Ki(Xi) xor E_Ki(Xi xor delta))_j |
computed with t random (key, plaintext) samples, for every round in a range.
Candidates: all 1-nibble differences (16 positions x 15 values) and, optionally, all 2-nibble differences
with values in {1,2,4,8} (C(16,2) x 16).
Usage: python -m scripts.bias_score <cipher: midori64|prince> <r_min> <r_max> <t> [--two]
Output: probes/bias_<cipher>.jsonl (one line per delta with per-round scores)."""
import sys, json, itertools, time, pathlib
import numpy as np
from nd import midori, prince

def _fwd(p, k0, k1, r):
    hi, lo = prince.PrinceForwardOnly.encrypt((p >> np.uint64(32), p & np.uint64(0xFFFFFFFF)), (k0, k1, r))
    return (hi << np.uint64(32)) | lo

ENC = {"midori64": lambda p, k0, k1, r: midori.encrypt_rounds(p, k0, k1, r),
       "prince": lambda p, k0, k1, r: prince.encrypt_rounds(p, k0, k1, *prince.Prince.split_rounds(r)),
       "prince_fwd_bspm": _fwd}
SH = np.arange(63, -1, -1, dtype=np.uint64)


def bias(cname, delta, r, t, rng):
    k0 = rng.integers(0, 2**63, t, dtype=np.uint64) ^ (rng.integers(0, 2, t, dtype=np.uint64) << np.uint64(63))
    k1 = rng.integers(0, 2**63, t, dtype=np.uint64) ^ (rng.integers(0, 2, t, dtype=np.uint64) << np.uint64(63))
    p = rng.integers(0, 2**63, t, dtype=np.uint64) ^ (rng.integers(0, 2, t, dtype=np.uint64) << np.uint64(63))
    d = ENC[cname](p, k0, k1, r) ^ ENC[cname](p ^ np.uint64(delta), k0, k1, r)
    bits = ((d[:, None] >> SH) & np.uint64(1)).astype(np.float32)
    return float(np.abs(0.5 - bits.mean(axis=0)).mean())


def nib(pos, val): return val << (60 - 4 * pos)


if __name__ == "__main__":
    cname, rmin, rmax, t = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    cands = [(f"n{p}={v:x}", nib(p, v)) for p in range(16) for v in range(1, 16)]
    if "--two" in sys.argv:
        cands += [(f"n{p}={a:x},n{q}={b:x}", nib(p, a) | nib(q, b))
                  for p, q in itertools.combinations(range(16), 2) for a in (1, 2, 4, 8) for b in (1, 2, 4, 8)]
    out = pathlib.Path("probes"); out.mkdir(exist_ok=True)
    f = open(out / f"bias_{cname}.jsonl", "w")
    # random-pair noise floor: expected |0.5 - mean| for t fair bits ~ sqrt(2/(pi*t))/2
    floor = (2 / (np.pi * t)) ** 0.5 / 2
    print(f"{len(cands)} candidates, t={t}, noise floor ~ {floor:.5f}", flush=True)
    t0 = time.time()
    for name, d in cands:
        rng = np.random.default_rng(12345)  # same samples for every delta (paired comparison)
        sc = {r: bias(cname, d, r, t, rng) for r in range(rmin, rmax + 1)}
        rec = dict(cipher=cname, delta=f"{d:016x}", name=name, scores=sc, floor=floor)
        f.write(json.dumps(rec) + "\n")
    print(f"done in {time.time()-t0:.0f}s", flush=True)
    rows = [json.loads(l) for l in open(out / f"bias_{cname}.jsonl")]
    for r in range(rmin, rmax + 1):
        top = sorted(rows, key=lambda x: -x["scores"][str(r)])[:8]
        print(f"\n round {r}: top deltas (score / floor)")
        for x in top:
            print(f"   {x['name']:22s} {x['delta']}  {x['scores'][str(r)]:.5f}  ({x['scores'][str(r)]/floor:.1f}x)")

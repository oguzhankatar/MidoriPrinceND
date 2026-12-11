"""Empirical bias of published differential-linear (DL) distinguishers for Midori64 in OUR implementation.
Purpose: (i) check that our round counting (r = r-1 full rounds + final SubCell + WK) matches the counting of
Yan et al. (CANS 2024, Table 2, p. 235: '4-round' = 3 full rounds + SB), (ii) put classical and neural
distinguishers on the same data-complexity scale (scripts/data_complexity.py).
Bias convention (Yan et al., Sec. 2.1): Pr[<O, C xor C'> = 0] = 1/2 + eps; |eps| reported.
Random key per sample (expectation equals the key-averaged bias). Nibble s0 = most significant (our convention).
Usage: python -m scripts.dl_check <rounds> <log2_samples> [workers]  -> appends JSON line to analysis/dl_check.jsonl"""
import sys, json, math, time, os
import numpy as np
from multiprocessing import Pool
from nd.midori import encrypt_rounds

# (rounds, input difference, output mask) as printed in Yan et al., Table 2 (p. 235)
YAN = {4: (0x000000000a000000, 0x0000000000000020),
       5: (0x000a00000a00a000, 0x0000000005000000),
       6: (0x00a0000aa0000000, 0x0000000200000000)}
YAN_EXP = {4: -3.20, 5: -7.98, 6: -13.30}
YAN_EST = {4: -3.19, 5: -7.83, 6: -14.43}
CHUNK = 1 << 21


def parity64(x):
    x = x ^ (x >> np.uint64(32)); x = x ^ (x >> np.uint64(16)); x = x ^ (x >> np.uint64(8))
    x = x ^ (x >> np.uint64(4)); x = x ^ (x >> np.uint64(2)); x = x ^ (x >> np.uint64(1))
    return (x & np.uint64(1)).astype(np.uint8)


def work(args):
    r, din, mask, seed = args
    rng = np.random.default_rng(seed)
    full = np.iinfo(np.uint64).max
    p = rng.integers(0, full, CHUNK, dtype=np.uint64, endpoint=True)
    k0 = rng.integers(0, full, CHUNK, dtype=np.uint64, endpoint=True)
    k1 = rng.integers(0, full, CHUNK, dtype=np.uint64, endpoint=True)
    c0 = encrypt_rounds(p, k0, k1, r); c1 = encrypt_rounds(p ^ np.uint64(din), k0, k1, r)
    return int(CHUNK - parity64((c0 ^ c1) & np.uint64(mask)).sum())  # count of <O, dC> = 0


if __name__ == "__main__":
    r, lg = int(sys.argv[1]), int(sys.argv[2]); workers = int(sys.argv[3]) if len(sys.argv) > 3 else os.cpu_count()
    din, mask = YAN[r]; n_chunks = max(1, (1 << lg) // CHUNK); t0 = time.time()
    with Pool(workers) as pool:
        zeros = sum(pool.imap_unordered(work, [(r, din, mask, 7_000_000 * r + i) for i in range(n_chunks)]))
    n = n_chunks * CHUNK; eps = zeros / n - 0.5; se = 0.5 / math.sqrt(n)
    rec = dict(rounds=r, delta=hex(din), mask=hex(mask), n=n, zeros=zeros, eps=eps, se=se,
               log2_abs_eps=math.log2(abs(eps)) if eps else None, ci95=[eps - 1.96 * se, eps + 1.96 * se],
               yan_exp_log2=YAN_EXP[r], yan_est_log2=YAN_EST[r], seconds=round(time.time() - t0, 1))
    print(json.dumps(rec)); open("analysis/dl_check.jsonl", "a").write(json.dumps(rec) + "\n")

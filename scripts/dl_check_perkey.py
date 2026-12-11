"""Per-key bias of Yan et al.'s Midori64 DL distinguishers (fixed key per chunk of 2^21 plaintexts).
Usage: python -m scripts.dl_check_perkey <rounds> <n_keys> [workers] -> analysis/dl_check_perkey_r<r>.json"""
import sys, json, math, os
import numpy as np
from multiprocessing import Pool
from nd.midori import encrypt_rounds
from scripts.dl_check import YAN, CHUNK, parity64


def work(args):
    r, din, mask, seed = args
    rng = np.random.default_rng(seed); full = np.iinfo(np.uint64).max
    k0, k1 = (np.uint64(rng.integers(0, full, dtype=np.uint64, endpoint=True)) for _ in range(2))
    p = rng.integers(0, full, CHUNK, dtype=np.uint64, endpoint=True)
    c0 = encrypt_rounds(p, k0, k1, r); c1 = encrypt_rounds(p ^ np.uint64(din), k0, k1, r)
    z = int(CHUNK - parity64((c0 ^ c1) & np.uint64(mask)).sum())
    return dict(k0=hex(int(k0)), k1=hex(int(k1)), eps=z / CHUNK - 0.5)


if __name__ == "__main__":
    r, nk = int(sys.argv[1]), int(sys.argv[2]); workers = int(sys.argv[3]) if len(sys.argv) > 3 else os.cpu_count()
    din, mask = YAN[r]
    with Pool(workers) as pool:
        res = list(pool.imap(work, [(r, din, mask, 9_000_000 * r + i) for i in range(nk)]))
    e = np.array([x["eps"] for x in res]); se = 0.5 / math.sqrt(CHUNK)
    summ = dict(rounds=r, n_keys=nk, per_key_samples=CHUNK, per_key_se=se, mean_signed=float(e.mean()),
                log2_abs_mean_signed=math.log2(abs(e.mean())), mean_abs=float(np.abs(e).mean()),
                log2_mean_abs=math.log2(np.abs(e).mean()), rms=float(np.sqrt((e ** 2).mean())),
                log2_rms_minus_noise=0.5 * math.log2(max((e ** 2).mean() - se ** 2, 1e-30)),
                frac_positive=float((e > 0).mean()), quantiles=[float(q) for q in np.quantile(e, [0, .1, .25, .5, .75, .9, 1])])
    print(json.dumps(summ)); json.dump(dict(summary=summ, keys=res), open(f"analysis/dl_check_perkey_r{r}.json", "w"), indent=1)

"""Key-mixture data complexity N_mix from per-key moments (CPU).

Under one fixed key K the sum of N per-pair statistics is, for large N, normal with mean N m(K) and variance N s(K)^2
(central limit theorem; the statistics of different pairs are independent given K). Under one unknown random key the
trial sum is therefore a mixture of normals over keys. N_mix is the smallest N at which the 1% quantile of the
real-pair mixture exceeds the 99% quantile of the random-pair mixture, computed with the
measured keys as the key distribution (Monte Carlo, 4*10^5 trial sums per class and N; bisection on log2 N); a 95%
interval is obtained by resampling keys (100 replicates). The per-key means contain estimation noise, which widens the
mixture; it is removed by shrinking the per-key means towards their average by sqrt(1 - SE^2 / variance) (SE: standard
error of a per-key mean). The shrinkage factor is re-estimated inside every bootstrap replicate, so that the
interval includes its uncertainty; the value without shrinkage (log2_N_mix_unshrunk) is an upper sensitivity bound. The normal approximation per key requires N large enough for the central limit theorem; it is
checked against the empirical N where both exist (col4 behind the six-round prefix; DL at five rounds). At five rounds
the col4 statistic is too skewed for N of about 2^10, and its N_mix is reported only as a diagnostic.
Inputs: perkey records of analysis/empirical_n.jsonl (moments m1, s1, m0, s0 per key); analysis/dl_check_perkey_r5.json
and analysis/dl_perkey_gpu_r6.json (two-sided DL statistic |sum (T - 1/2)|, per-key bias eps, variance 1/4 per pair).
Order: the Monte Carlo draws come from one generator, so the records are processed in a fixed order: the five per-key
statistics of the original analysis, then the two DL records, then per-key statistics added later (2026-12-07: the
six-round values of the other network configurations), in file order. Earlier values are therefore unchanged.
Output: analysis/mixture_n.json
Usage: python scripts/mixture_n.py"""
import json, math, subprocess
import numpy as np

rng = np.random.default_rng(20261130)
M = 400_000


def g(logN, m1, s1, m0, s0, two_sided=False):
    N = 2.0 ** logN
    k = rng.integers(0, len(m1), M); j = rng.integers(0, len(m0), M)
    real = N * m1[k] + math.sqrt(N) * s1[k] * rng.standard_normal(M)
    rand = N * m0[j] + math.sqrt(N) * s0[j] * rng.standard_normal(M)
    if two_sided:
        real, rand = np.abs(real), np.abs(rand)
    return np.quantile(real, 0.01) - np.quantile(rand, 0.99)


def root(m1, s1, m0, s0, two_sided=False, lo=0.0, hi=40.0):
    if g(hi, m1, s1, m0, s0, two_sided) <= 0:
        return float("inf")
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if g(mid, m1, s1, m0, s0, two_sided) > 0:
            hi = mid
        else:
            lo = mid
        if hi - lo < 0.005:
            break
    return 0.5 * (lo + hi)


def shrink(m, se):
    se = np.broadcast_to(np.asarray(se, float), m.shape)
    v = m.var()
    f = math.sqrt(max(0.0, 1 - float(np.mean(se ** 2)) / v)) if v > 0 else 0.0
    return m.mean() + (m - m.mean()) * f


def with_ci(m1, s1, m0, s0, se1, se0, two_sided=False, B=100):
    """m1, m0: raw per-key means; se1, se0: their standard errors (scalar or per key). Shrinkage inside each replicate."""
    se1 = np.broadcast_to(np.asarray(se1, float), m1.shape); se0 = np.broadcast_to(np.asarray(se0, float), m0.shape)
    est = root(shrink(m1, se1), s1, shrink(m0, se0), s0, two_sided)
    bs = []
    for _ in range(B):
        idx = rng.integers(0, len(m1), len(m1))
        bs.append(root(shrink(m1[idx], se1[idx]), s1[idx], shrink(m0[idx], se0[idx]), s0[idx], two_sided))
    bs = np.array(bs); fin = bs[np.isfinite(bs)]
    return dict(log2_N_mix=est, ci95=[float(np.quantile(fin, 0.025)), float(np.quantile(fin, 0.975))] if len(fin) else None,
                n_keys=len(m1), boot_infinite=int((~np.isfinite(bs)).sum()))


if __name__ == "__main__":
    out = []
    last = {}
    for l in open("analysis/empirical_n.jsonl"):
        r = json.loads(l)
        if r["mode"] == "perkey":
            last[(r.get("cipher", "midori64"), r["rounds"], r["statistic"])] = r
    ORIGINAL = [("midori64", 5, "classical:cols_nb:32"), ("midori64", 6, "classical:cols_nb:32:prefix"),
                ("midori64", 6, "neural:a66377279c9d"), ("midori64", 6, "neural:695f9e4712c8"), ("midori64", 6, "neural:5e1da3568d0b")]
    assert list(last)[:5] == ORIGINAL
    later = list(last)[5:]

    def perkey_record(key):
        c, rr, st = key; r = last[key]
        K = r["keys"]
        m1 = np.array([k["m1"] for k in K]); s1 = np.array([k["s1"] for k in K])
        m0 = np.array([k["m0"] for k in K]); s0 = np.array([k["s0"] for k in K])
        n = r["n_per_class"]
        res = with_ci(m1, s1, m0, s0, s1 / math.sqrt(n), s0 / math.sqrt(n)); res.update(cipher=c, rounds=rr, statistic=st, source="empirical_n perkey",
                                                  log2_N_mix_unshrunk=root(m1, s1, m0, s0), n_per_class_key=n)
        out.append(res); print(res, flush=True)
    for key in ORIGINAL:
        perkey_record(key)
    for f, rr in (("analysis/dl_check_perkey_r5.json", 5), ("analysis/dl_perkey_gpu_r6.json", 6)):
        d = json.load(open(f)); e0 = np.array([k["eps"] for k in d["keys"]])
        half = np.full(len(e0), 0.5)
        res = with_ci(e0, half, np.zeros(len(e0)), half, d["summary"]["per_key_se"], 0.0, two_sided=True)
        res["log2_N_mix_unshrunk"] = root(e0, half, np.zeros(len(e0)), half, True)
        res.update(cipher="midori64", rounds=rr, statistic="dl2", source=f,
                   note="per-key eps includes measurement noise (SE %.2g)" % d["summary"]["per_key_se"])
        out.append(res); print(res, flush=True)
    for key in later:
        perkey_record(key)
    rec = dict(records=out, git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
               trial_sums_per_class=M, bootstrap=100, shrinkage=True, shrinkage_in_bootstrap=True)
    json.dump(rec, open("analysis/mixture_n.json", "w"), indent=1)

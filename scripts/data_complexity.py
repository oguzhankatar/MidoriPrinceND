"""Neural and differential-linear (DL) distinguishers on one data-complexity scale.
Task for both: given N chosen-plaintext pairs (P, P xor Delta) encrypted under one unknown key, decide 'cipher' vs
'random'. Error target: alpha = beta = 1% (false alarm / miss).
Neural: per-pair statistic = calibrated log-likelihood ratio (Platt on the validation set, stored in the record);
        decision = sum over N pairs > t_N = N*m0 + z*s0*sqrt(N) (offline class statistics). Reported: (i) Gaussian approximation N_G = ((z*s0 + z*s1)/(m1-m0))^2 from
        own-test scores, (ii) smallest N on a grid whose bootstrap error rates (2000 groups per class, drawn with
        replacement from the own test set) are both <= 1%.
DL:     per-pair statistic = 1[<O, C xor C'> = 0], mean 1/2+eps vs 1/2, variance ~1/4 -> N_G = (z/eps)^2 (z = 2.326).
Usage: python -m scripts.data_complexity results_v2/results.jsonl > analysis/data_complexity.md"""
import sys, json, math, collections, zlib
import numpy as np
from scipy.stats import norm

Z = norm.ppf(0.99)
def neural(rec, path="results_v2/scores"):
    d = np.load(f"{path}/{rec['run_id']}.npz"); a, b = rec["test"]["platt"]
    llr = a * d["test_logits"].astype(np.float64) + b; y = d["test_labels"]
    s1, s0 = llr[y == 1], llr[y == 0]
    m1, m0, sd1, sd0 = s1.mean(), s0.mean(), s1.std(), s0.std()
    ng = ((Z * sd0 + Z * sd1) / (m1 - m0)) ** 2 if m1 > m0 else float("inf")
    emp = None; rng = np.random.default_rng(zlib.crc32(rec["run_id"].encode()))   # one generator per run
    if np.isfinite(ng) and rec["best_val_acc"] > 0.5015 and ng < 1e5:   # bootstrap only for runs that learned
        for n in sorted({int(round(ng * f)) for f in (0.25, 0.35, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4, 1.7, 2.0)} | {1}):
            if n < 1: continue
            g1 = np.array([s1[rng.integers(0, len(s1), n)].sum() for _ in range(2000)])
            g0 = np.array([s0[rng.integers(0, len(s0), n)].sum() for _ in range(2000)])
            t = n * m0 + Z * sd0 * np.sqrt(n)   # t_N = N*m0 + z*s0*sqrt(N)
            if (g1 <= t).mean() <= 0.01 and (g0 > t).mean() <= 0.01: emp = n; break
    return ng, emp


def dl(eps): return (Z / abs(eps)) ** 2


if __name__ == "__main__":
    recs = [json.loads(l) for l in open(sys.argv[1])]
    recs = [r for r in recs if not r["git_dirty"]]
    g = collections.defaultdict(list)
    for r in recs: g[(r["cipher"], r["rounds"], r["delta"], r["rep"], r.get("tag", ""))].append(r)
    print("# Data complexity at alpha = beta = 1%\n")
    print("## Neural distinguishers (own test set, 10^6 pairs per run)\n")
    print("| cipher | rounds | delta | rep | tag | seed | acc | N_Gauss | log2 | N_bootstrap (grid) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for k, rs in sorted(g.items()):
        for r in sorted(rs, key=lambda r: r["seed"]):
            ng, emp = neural(r)
            print(f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {k[4]} | {r['seed']} | {r['test_full']['acc']:.4f} | "
                  f"{ng:.3g} | {math.log2(ng) if np.isfinite(ng) else float('inf'):.2f} | {emp} |")
    print("\n## DL distinguishers of Yan et al. (CANS 2024), biases as published and as measured here\n")
    print("| rounds | source of eps | log2 abs(eps) | N_Gauss | log2 N |")
    print("|---|---|---|---|---|")
    rows = [(4, "Yan exp.", 2 ** -3.20), (4, "Yan est.", 2 ** -3.19), (5, "Yan exp.", 2 ** -7.98), (5, "Yan est.", 2 ** -7.83),
            (6, "Yan exp.", 2 ** -13.30), (6, "Yan est.", 2 ** -14.43)]
    try:
        for l in open("analysis/dl_check.jsonl"):
            m = json.loads(l); rows.append((m["rounds"], f"ours, random key per pair (n=2^{math.log2(m['n']):.0f})", m["eps"]))
    except FileNotFoundError: pass
    for rr in (4, 5, 6):
        for fn in (f"analysis/dl_check_perkey_r{rr}.json", f"analysis/dl_perkey_gpu_r{rr}.json"):
            try:
                d = json.load(open(fn)); s = d["summary"]
            except FileNotFoundError:
                continue
            nk = s["n_keys"]; ae = np.abs([k["eps"] for k in d["keys"]])
            rows.append((rr, f"ours, fixed key: RMS minus noise over {nk} keys", 2 ** s["log2_rms_minus_noise"]))
            rows.append((rr, f"ours, fixed key: mean abs over {nk} keys", s["mean_abs"]))
            rows.append((rr, f"ours, fixed key: median key (abs eps, {nk} keys; per-key SE 2^{math.log2(s['per_key_se']):.1f})", float(np.median(ae))))
            rows.append((rr, f"ours, fixed key: 90th-percentile key (abs eps, {nk} keys)", float(np.quantile(ae, 0.9))))
            break
    for rr, src, e in sorted(rows, key=lambda t: t[0]):
        print(f"| {rr} | {src} | {math.log2(abs(e)):.2f} | {dl(e):.3g} | {math.log2(dl(e)):.2f} |")

"""Readings of the published Midori64 DL biases (Yan et al.) from the per-key measurements (CPU only).
1. Key-nibble model at five rounds: eps(K) predicted by the value x = K0[s11] (16 levels from
   analysis/dl_keybits_nibvals11_r5.json, other key bits averaged); compared with the 128 per-key measurements
   (variance explained, residual SD against the per-key sampling SE).
2. Bootstrap over keys (10^4 resamples) of the key-averaged readings: signed mean, mean |eps|, noise-corrected RMS,
   median |eps|, at five rounds (128 keys) and six rounds (32 keys).
3. Simulation of the averaging protocol stated by Yan et al. (Table 2, p. 235: 2^10 random keys, 2^6 / 2^16 / 2^32
   plaintext samples per key at 4 / 5 / 6 rounds): keys drawn from the measured per-key biases (five rounds also from
   the nibble model), binomial noise per key; distribution of the estimators mean |eps_hat|, RMS(eps_hat), |mean eps_hat|.
4. Exact key-averaged quantities of the five-round function (Parseval): mean = w_0, RMS = (sum_u w_u^2)^(1/2).
The five-round function is the exact one of scripts/dl_exact.py (eps of K0[s11] = x is eps(k = x xor
alpha_0[s11]) with alpha_0[s11] = 1); the measured 16 values are kept for comparison. In the protocol simulation keys are
resampled in every replicate (key-sampling uncertainty), and the six-round per-key biases are shrunk towards their mean
to remove the per-key measurement noise (factor sqrt(1 - SE^2 / variance)). The alternative reading of the sample
sizes as totals over the 2^10 keys is simulated as well.
Output: analysis/dl_readings.json"""
import json, math
import numpy as np

rng = np.random.default_rng(20261129)
r5 = json.load(open("analysis/dl_check_perkey_r5.json")); r6 = json.load(open("analysis/dl_perkey_gpu_r6.json"))
nv = json.load(open("analysis/dl_keybits_nibvals11_r5.json"))
lev_meas = np.array(nv["eps"]); se_lev = nv["se_eps"]
from fractions import Fraction as _F
_ex = [float(_F(v)) for v in json.load(open("analysis/dl_exact_r5.json"))["eps"]]
lev = np.array([_ex[x ^ 1] for x in range(16)])
e5 = np.array([k["eps"] for k in r5["keys"]]); se5 = r5["summary"]["per_key_se"]
x5 = np.array([int(k["k0"], 16) >> (4 * (15 - 11)) & 0xF for k in r5["keys"]])
e6 = np.array([k["eps"] for k in r6["keys"]]); se6 = r6["summary"]["per_key_se"]
PUB = {5: -7.98, 6: -13.30}; EST = {5: -7.83, 6: -14.43}
out = {}

# 1. nibble model
pred = lev[x5]; res = e5 - pred
out["nibble_model_r5"] = dict(levels=lev.tolist(), levels_measured=lev_meas.tolist(),
                              chi2_measured_vs_exact=float((((lev_meas - lev) / se_lev) ** 2).sum()), se_level=se_lev, per_key_se=se5,
                              var_explained=float(1 - res.var() / e5.var()), residual_sd=float(res.std()),
                              residual_sd_excess=float(math.sqrt(max(res.var() - se5 ** 2, 0))),
                              n_keys=len(e5), counts_by_level_class={
                                  "neg (k45=k47)": int(np.sum(pred < 0)), "+0.0021": int(np.sum(np.isclose(pred, lev[3], atol=3e-4))),
                                  "+0.0051": int(np.sum(np.isclose(pred, lev[4], atol=3e-4))), "+0.0081": int(np.sum(np.isclose(pred, lev[1], atol=3e-4)))},
                              sign_agreement=float(np.mean(np.sign(pred) == np.sign(e5))))
H = np.array([[(-1) ** bin(u & x).count("1") for x in range(16)] for u in range(16)]); w = H @ lev / 16
out["nibble_model_r5"].update(walsh=w.tolist(), mean_exact=float(w[0]), rms_exact=float(math.sqrt((w ** 2).sum())),
                              mean_abs_exact=float(np.abs(lev).mean()), median_abs_exact=float(np.median(np.abs(lev))),
                              log2=dict(mean=math.log2(abs(w[0])), rms=0.5 * math.log2((w ** 2).sum()),
                                        mean_abs=math.log2(np.abs(lev).mean()), median_abs=math.log2(np.median(np.abs(lev)))))


# 2. bootstrap over keys
def readings(e, se):
    return dict(mean=e.mean(), mean_abs=np.abs(e).mean(), rms=math.sqrt(max((e ** 2).mean() - se ** 2, 1e-30)),
                median_abs=np.median(np.abs(e)))


for r, e, se in ((5, e5, se5), (6, e6, se6)):
    pt = readings(e, se); B = [readings(e[rng.integers(0, len(e), len(e))], se) for _ in range(10000)]
    o = {}
    for k in pt:
        v = np.array([b[k] for b in B])
        lo, hi = np.quantile(v, [0.025, 0.975])
        o[k] = dict(value=float(pt[k]), ci95=[float(lo), float(hi)],
                    log2=float(math.log2(abs(pt[k]))) if pt[k] != 0 else None,
                    log2_ci95=[float(math.log2(abs(lo))) if lo > 0 else None, float(math.log2(hi)) if hi > 0 else None])
    o["n_keys"] = len(e); o["per_key_se"] = se; o["frac_positive"] = float(np.mean(e > 0))
    o["n_resolved_2se"] = int(np.sum(np.abs(e) > 2 * se)); o["published_log2"] = PUB[r]; o["estimated_log2_yan"] = EST[r]
    out[f"bootstrap_r{r}"] = o


# 3. Yan protocol simulation
def yan_sim(pool, n_samples, reps=2000, resample=True):
    res = {"mean_abs": [], "rms": [], "abs_mean": []}
    for _ in range(reps):
        pl = rng.choice(pool, len(pool)) if resample else pool
        eps = rng.choice(pl, 1024)
        p = np.clip(0.5 + eps, 0, 1)
        eh = rng.binomial(n_samples, p) / n_samples - 0.5
        res["mean_abs"].append(np.abs(eh).mean()); res["rms"].append(math.sqrt((eh ** 2).mean())); res["abs_mean"].append(abs(eh.mean()))
    return {k: dict(log2_median=float(np.log2(np.median(v))), log2_q025=float(np.log2(np.quantile(v, 0.025))),
                    log2_q975=float(np.log2(np.quantile(v, 0.975)))) for k, v in res.items()}


shrink = lambda e, se: e.mean() + (e - e.mean()) * math.sqrt(max(0.0, 1 - se ** 2 / e.var()))
out["yan_protocol_r5_measured_keys"] = yan_sim(shrink(e5, se5), 1 << 16)
out["yan_protocol_r5_nibble_model"] = yan_sim(lev, 1 << 16, resample=False)
out["yan_protocol_r6_measured_keys"] = yan_sim(shrink(e6, se6), 1 << 32, reps=1000)
out["yan_protocol_total_reading"] = {"r5": yan_sim(lev, (1 << 16) // 1024, resample=False),
                                     "r6": yan_sim(shrink(e6, se6), (1 << 32) // 1024, reps=1000)}
import subprocess
out["git_commit"] = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
json.dump(out, open("analysis/dl_readings.json", "w"), indent=1)
nm = out["nibble_model_r5"]
print("nibble model: R2=%.3f resid_sd=%.2e (key SE %.2e) excess=%.2e sign agreement=%.3f" % (nm["var_explained"], nm["residual_sd"], se5, nm["residual_sd_excess"], nm["sign_agreement"]))
print("counts", nm["counts_by_level_class"], "exact log2", {k: round(v, 2) for k, v in nm["log2"].items()})
for r in (5, 6):
    b = out[f"bootstrap_r{r}"]
    print(r, {k: (round(b[k]["log2"], 2), [None if x is None else round(x, 2) for x in b[k]["log2_ci95"]]) for k in ("mean", "mean_abs", "rms", "median_abs")}, "resolved", b["n_resolved_2se"], "/", b["n_keys"])
print("chi2 measured vs exact", round(out["nibble_model_r5"]["chi2_measured_vs_exact"], 1))
print("total reading", {r: {a: round(v["log2_median"], 2) for a, v in d.items()} for r, d in out["yan_protocol_total_reading"].items()})
for k in ("yan_protocol_r5_measured_keys", "yan_protocol_r5_nibble_model", "yan_protocol_r6_measured_keys"):
    print(k, {a: (round(v["log2_median"], 2), round(v["log2_q025"], 2), round(v["log2_q975"], 2)) for a, v in out[k].items()})

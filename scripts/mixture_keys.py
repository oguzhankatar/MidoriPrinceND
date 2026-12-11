"""Key-count sensitivity of the key-mixture data complexity N_mix (CPU).

For each statistic with additional keys in analysis/perkey_extra.jsonl, the per-key moments of the original perkey
record (analysis/empirical_n.jsonl, the record that scripts/mixture_n.py uses: the last perkey record of the
statistic) are combined with those of the additional keys, and N_mix is computed exactly as in scripts/mixture_n.py
(shrinkage of the per-key means re-estimated in every bootstrap replicate, 100 key-resampling replicates) from the
first 32 keys (the original keys), the first 64 and all keys. A separate generator is used, so the values from 32
keys differ from those of analysis/mixture_n.json only by Monte Carlo noise.
Usage: python -m scripts.mixture_keys   -> analysis/mixture_keys.json"""
import json, math, subprocess
import numpy as np
import scripts.mixture_n as MX

MX.rng = np.random.default_rng(20261208)

if __name__ == "__main__":
    last = {}
    for l in open("analysis/empirical_n.jsonl"):
        r = json.loads(l)
        if r["mode"] == "perkey":
            last[(r.get("cipher", "midori64"), r["rounds"], r["statistic"])] = r
    extra = {}
    for l in open("analysis/perkey_extra.jsonl"):
        r = json.loads(l)
        extra.setdefault((r["cipher"], r["rounds"], r["statistic"]), []).append(r)
    out = []
    for key, recs in extra.items():
        base = last[key]; n = base["n_per_class"]
        assert all(x["n_per_class"] == n for x in recs), key
        K = base["keys"] + [k for x in recs for k in x["keys"]]
        for nk in sorted({len(base["keys"]), 64, len(K)}):
            if nk > len(K):
                continue
            Ks = K[:nk]
            m1 = np.array([k["m1"] for k in Ks]); s1 = np.array([k["s1"] for k in Ks])
            m0 = np.array([k["m0"] for k in Ks]); s0 = np.array([k["s0"] for k in Ks])
            res = MX.with_ci(m1, s1, m0, s0, s1 / math.sqrt(n), s0 / math.sqrt(n))
            res.update(cipher=key[0], rounds=key[1], statistic=key[2], n_per_class_key=n,
                       log2_N_mix_unshrunk=MX.root(m1, s1, m0, s0))
            out.append(res); print(res, flush=True)
    rec = dict(records=out, git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
               trial_sums_per_class=MX.M, bootstrap=100, shrinkage=True, shrinkage_in_bootstrap=True)
    json.dump(rec, open("analysis/mixture_keys.json", "w"), indent=1)

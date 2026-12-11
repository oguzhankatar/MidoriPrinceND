"""Key dependence of trained Midori64 neural distinguishers: evaluate each model under FIXED keys.
For each of K keys: n pairs (exactly n/2 real, n/2 random) under that key; calibrated LLR (Platt from the record);
per-key accuracy and per-key Gaussian data complexity N_G (alpha = beta = 1%), as in scripts/data_complexity.py.
Usage: python -m scripts.neural_perkey <K> <log2_n> <run_id> [run_id ...] -> analysis/neural_perkey.jsonl"""
import sys, json, math
import numpy as np, torch
from scipy.stats import norm
from nd.midori import encrypt_rounds
from nd.data import to_bits, n_words
from nd.ciphers import CIPHERS
from nd.model import GohrNet

Z = norm.ppf(0.99)
recs = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}


def fixed_key_set(k0, k1, n, r, delta64, rep, rng):
    full = np.iinfo(np.uint64).max
    y = np.zeros(n, np.uint8); y[: n // 2] = 1
    p0 = rng.integers(0, full, n, dtype=np.uint64, endpoint=True)
    p1 = np.where(y == 1, p0 ^ np.uint64(delta64), rng.integers(0, full, n, dtype=np.uint64, endpoint=True))
    c0 = encrypt_rounds(p0, np.uint64(k0), np.uint64(k1), r); c1 = encrypt_rounds(p1, np.uint64(k0), np.uint64(k1), r)
    sp = lambda c: [(c >> np.uint64(32)) & np.uint64(0xFFFFFFFF), c & np.uint64(0xFFFFFFFF)]
    w = {"pair": sp(c0) + sp(c1), "pair_diff": sp(c0) + sp(c1) + sp(c0 ^ c1)}[rep]
    return to_bits(w, 32), y


if __name__ == "__main__":
    K, lg, ids = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]; n = 1 << lg
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    krng = np.random.default_rng(424242); full = np.iinfo(np.uint64).max
    keys = [(int(krng.integers(0, full, dtype=np.uint64, endpoint=True)), int(krng.integers(0, full, dtype=np.uint64, endpoint=True))) for _ in range(K)]
    for rid in ids:
        rec = recs[rid]; c = CIPHERS[rec["cipher"]]
        hi, lo = (int(x, 16) for x in rec["delta"].split(",")); d64 = (hi << 32) | lo
        m = GohrNet(num_words=n_words(c, rec["rep"]), word_bits=c.WORD, depth=rec["depth"]).to(dev)
        m.load_state_dict(torch.load(f"results_v2/{rid}.pt", map_location=dev)); m.eval()
        a, b = rec["test"]["platt"]; per = []
        for ki, (k0, k1) in enumerate(keys):
            X, y = fixed_key_set(k0, k1, n, rec["rounds"], d64, rec["rep"], np.random.default_rng(10_000 * ki + 77))
            with torch.no_grad():
                z = torch.cat([m(torch.from_numpy(X[i:i + 65536]).to(dev).float()).cpu() for i in range(0, n, 65536)]).double().numpy()
            llr = a * z + b; s1, s0 = llr[y == 1], llr[y == 0]
            dm = s1.mean() - s0.mean()
            ng = ((Z * s0.std() + Z * s1.std()) / dm) ** 2 if dm > 0 else float("inf")
            per.append(dict(k0=hex(k0), k1=hex(k1), acc=float(((llr > 0) == y).mean()), mean_llr_real=float(s1.mean()),
                            mean_llr_rand=float(s0.mean()), n_gauss=ng))
        accs = np.array([p["acc"] for p in per]); ngs = np.array([p["n_gauss"] for p in per])
        out = dict(run_id=rid, rounds=rec["rounds"], delta=rec["delta"], seed=rec["seed"], tag=rec.get("tag"), K=K, n_per_key=n,
                   acc_se_per_key=0.5 / math.sqrt(n), acc_mean=float(accs.mean()), acc_sd=float(accs.std(ddof=1)),
                   acc_q=[float(q) for q in np.quantile(accs, [0, .1, .5, .9, 1])],
                   log2_ngauss_median=float(np.log2(np.median(ngs))), log2_ngauss_q=[float(np.log2(q)) for q in np.quantile(ngs, [0, .1, .5, .9, 1])],
                   per_key=per)
        print(json.dumps({k: v for k, v in out.items() if k != "per_key"}), flush=True)
        open("analysis/neural_perkey.jsonl", "a").write(json.dumps(out) + "\n")

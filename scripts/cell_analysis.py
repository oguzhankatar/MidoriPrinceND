"""What carries the signal? Two cell-level analyses for Midori64 (16 nibbles s0..s15, s0 = most significant).
(1) Cipher side: per-cell distribution of the output difference dC_j = C_j xor C'_j for real pairs
    (P, P xor Delta) under random keys; statistical distance to uniform (random pairs give uniform dC_j) and the
    corresponding per-pair 'squared deflection' sum_v (p_v - 1/16)^2 * 16 (chi-square capacity).
(2) Model side: occlusion. For a trained model, replace cell j of BOTH ciphertexts by fresh random nibbles
    (independently per pair) and measure the drop in own-test-style accuracy (fresh 2^20 pairs, random keys).
Usage: python -m scripts.cell_analysis <rounds> <log2_n_cipher> [run_id|-] [delta64_hex] -> analysis/cell_analysis_r<r>[_d<delta>].json"""
import sys, json, math
import numpy as np, torch
from nd.midori import encrypt_rounds
from nd.data import to_bits, n_words
from nd.ciphers import CIPHERS
from nd.model import GohrNet

F = np.uint64(0xF)
cell = lambda x, j: ((x >> np.uint64(60 - 4 * j)) & F).astype(np.int64)


def cipher_side(r, d64, n, seed=1):
    rng = np.random.default_rng(seed); full = np.iinfo(np.uint64).max
    counts = np.zeros((16, 16)); done = 0
    while done < n:
        m = min(1 << 21, n - done)
        p, k0, k1 = (rng.integers(0, full, m, dtype=np.uint64, endpoint=True) for _ in range(3))
        dc = encrypt_rounds(p, k0, k1, r) ^ encrypt_rounds(p ^ np.uint64(d64), k0, k1, r)
        for j in range(16): counts[j] += np.bincount(cell(dc, j), minlength=16)
        done += m
    pr = counts / n
    tv = 0.5 * np.abs(pr - 1 / 16).sum(1); cap = 16 * ((pr - 1 / 16) ** 2).sum(1)
    noise_cap = 15 / n  # expected capacity of a uniform sample of size n (chi-square / n)
    return dict(tv=tv.tolist(), capacity=cap.tolist(), capacity_noise_level=noise_cap, p_zero_diff=pr[:, 0].tolist())


def model_side(rid, n=1 << 20, seed=2):
    rec = next(json.loads(l) for l in open("results_v2/results.jsonl") if json.loads(l)["run_id"] == rid)
    c = CIPHERS["midori64"]; dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    m = GohrNet(num_words=n_words(c, rec["rep"]), word_bits=32, depth=rec["depth"]).to(dev)
    m.load_state_dict(torch.load(f"results_v2/{rid}.pt", map_location=dev)); m.eval()
    hi, lo = (int(x, 16) for x in rec["delta"].split(",")); d64 = np.uint64((hi << 32) | lo)
    rng = np.random.default_rng(seed); full = np.iinfo(np.uint64).max
    y = rng.integers(0, 2, n).astype(np.uint8)
    p0, k0, k1, rnd = (rng.integers(0, full, n, dtype=np.uint64, endpoint=True) for _ in range(4))
    p1 = np.where(y == 1, p0 ^ d64, rnd)
    c0, c1 = encrypt_rounds(p0, k0, k1, rec["rounds"]), encrypt_rounds(p1, k0, k1, rec["rounds"])
    def acc(a, b):
        sp = lambda c: [(c >> np.uint64(32)) & np.uint64(0xFFFFFFFF), c & np.uint64(0xFFFFFFFF)]
        w = {"pair": sp(a) + sp(b), "pair_diff": sp(a) + sp(b) + sp(a ^ b)}[rec["rep"]]
        X = to_bits(w, 32)
        with torch.no_grad():
            z = torch.cat([m(torch.from_numpy(X[i:i + 65536]).to(dev).float()).cpu() for i in range(0, n, 65536)])
        return float(((z.numpy() > 0) == y).mean())
    base = acc(c0, c1); drops = []
    for j in range(16):
        sh = np.uint64(60 - 4 * j); mask = ~(F << sh)
        r0 = rng.integers(0, 16, n, dtype=np.uint64) << sh; r1 = rng.integers(0, 16, n, dtype=np.uint64) << sh
        drops.append(base - acc((c0 & mask) | r0, (c1 & mask) | r1))
    return dict(run_id=rid, base_acc=base, acc_se=0.5 / math.sqrt(n), occlusion_drop=drops)


if __name__ == "__main__":
    r, lg = int(sys.argv[1]), int(sys.argv[2]); rid = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
    d64 = int(sys.argv[4], 16) if len(sys.argv) > 4 else 0xa; suffix = "" if d64 == 0xa else f"_d{d64:x}"
    out = dict(rounds=r, delta=hex(d64), n_cipher=1 << lg, cipher_side=cipher_side(r, d64, 1 << lg))
    if rid: out["model_side"] = model_side(rid)
    json.dump(out, open(f"analysis/cell_analysis_r{r}{suffix}.json", "w"), indent=1)
    cs = out["cipher_side"]
    print("cell | TV | capacity | P(dC_j=0) | occlusion drop")
    for j in range(16):
        od = out["model_side"]["occlusion_drop"][j] if rid else float("nan")
        print(f"s{j:<2} | {cs['tv'][j]:.5f} | {cs['capacity'][j]:.3e} | {cs['p_zero_diff'][j]:.5f} | {od:+.5f}")
    print("capacity noise level", cs["capacity_noise_level"], "base acc", out.get("model_side", {}).get("base_acc"))

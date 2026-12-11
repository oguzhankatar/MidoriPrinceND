"""Direct simulation of the N-pair distinguishing test (validates the Gaussian data-complexity estimate).
For a trained Midori64 model applied at <rounds_eval> with input difference <delta_eval>:
 1. Calibration (offline): class-conditional mean/SD of the per-pair LLR from 2^lg_cal pairs per class.
 2. Threshold for N pairs: t = N*m0 + z*s0*sqrt(N), z = Phi^-1(0.99).
 3. T independent trials per class, each with N fresh pairs under ONE fresh random key (fixed within the trial):
    'cipher' trials use pairs (P, P xor Delta); 'random' trials use (P, P') with P' uniform. Decide cipher if sum > t.
Reports false-alarm and miss rates with Wilson 95% intervals. Deterministic seeds (zlib.crc32), stored in the output.
Usage: python -m scripts.ntest_validate <run_id> <rounds_eval> <delta hi,lo> <log2_cal> <N> <T> [label]
Per-trial sums and the threshold are also saved to analysis/ntest_sums_<label>.npz (labels r5_fig and r6_fig:
the runs whose per-trial sums are kept).
-> analysis/ntest_validate.jsonl"""
import sys, json, math, time, zlib
import numpy as np, torch
from scipy.stats import norm
from nd.model import GohrNet
from nd.data import n_words
from nd.ciphers import CIPHERS
from nd.midori_torch import MidoriTorch, delta_nibbles
from nd.stats import wilson_ci

Z = norm.ppf(0.99)


def llr_batch(m, mt, a, b, rep, r, dn, n, gen, real, key=None):
    ri = lambda k: torch.randint(0, 16, (k, 16), device=mt.dev, generator=gen)
    if key is None: k0, k1 = ri(n), ri(n)
    else: k0, k1 = key[0].expand(n, 16), key[1].expand(n, 16)
    p0 = ri(n); p1 = p0 ^ dn if real else ri(n)
    c0, c1 = mt.encrypt(p0, k0, k1, r), mt.encrypt(p1, k0, k1, r)
    parts = {"pair": [c0, c1], "pair_diff": [c0, c1, c0 ^ c1]}[rep]
    X = torch.cat([mt.bits(t) for t in parts], 1).float()
    with torch.no_grad():
        z = torch.cat([m(X[i:i + 65536]) for i in range(0, n, 65536)]).double()
    return a * z + b


if __name__ == "__main__":
    rid, r, dstr, lgc, N, T = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    label = sys.argv[7] if len(sys.argv) > 7 else ""
    rec = next(json.loads(l) for l in open("results_v2/results.jsonl") if json.loads(l)["run_id"] == rid)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); c = CIPHERS["midori64"]; mt = MidoriTorch(dev)
    m = GohrNet(num_words=n_words(c, rec["rep"]), word_bits=32, depth=rec["depth"]).to(dev)
    m.load_state_dict(torch.load(f"results_v2/{rid}.pt", map_location=dev)); m.eval()
    a, b = rec["test"]["platt"]; dn = delta_nibbles(tuple(int(x, 16) for x in dstr.split(",")), dev)
    seed = zlib.crc32(f"ntest|{rid}|{r}|{dstr}|{lgc}|{N}|{T}|{label}".encode())
    gen = torch.Generator(device=dev); gen.manual_seed(seed); t0 = time.time()
    chunk = 1 << 20; st = {}
    for real in (True, False):
        s1 = s2 = 0.0; cnt = 0
        for _ in range((1 << lgc) // chunk):
            v = llr_batch(m, mt, a, b, rec["rep"], r, dn, chunk, gen, real); s1 += float(v.sum()); s2 += float((v * v).sum()); cnt += chunk
        st[real] = (s1 / cnt, math.sqrt(s2 / cnt - (s1 / cnt) ** 2))
    m1, sd1 = st[True]; m0, sd0 = st[False]
    thr = N * m0 + Z * sd0 * math.sqrt(N)
    ng = ((Z * sd0 + Z * sd1) / (m1 - m0)) ** 2
    errs = {}; sums = {}
    for real in (True, False):
        wrong = 0; sl = []
        for _ in range(T):
            key = (torch.randint(0, 16, (1, 16), device=dev, generator=gen), torch.randint(0, 16, (1, 16), device=dev, generator=gen))
            s = 0.0; left = N
            while left > 0:
                n = min(chunk, left); s += float(llr_batch(m, mt, a, b, rec["rep"], r, dn, n, gen, real, key).sum()); left -= n
            wrong += int((s <= thr) if real else (s > thr)); sl.append(s)
        errs["miss" if real else "false_alarm"] = (wrong, T, wilson_ci(wrong, T)); sums[real] = sl
    out = dict(run_id=rid, eval_rounds=r, eval_delta=dstr, label=label, seed=seed, cal_pairs_per_class=1 << lgc,
               m1=m1, sd1=sd1, m0=m0, sd0=sd0, n_gauss_cal=ng, log2_n_gauss_cal=math.log2(ng), N=N, log2_N=math.log2(N),
               threshold=thr, trials_per_class=T, miss=errs["miss"], false_alarm=errs["false_alarm"], seconds=round(time.time() - t0, 1))
    print(json.dumps(out)); open("analysis/ntest_validate.jsonl", "a").write(json.dumps(out) + "\n")
    np.savez(f"analysis/ntest_sums_{label}.npz", sums_cipher=np.array(sums[True]), sums_random=np.array(sums[False]),
             threshold=thr, N=N, m1=m1, sd1=sd1, m0=m0, sd0=sd0, seed=seed)

"""Distinguisher for r+1 rounds = 1-round differential prefix + trained r-round neural model, measured on the GPU.
Prefix (Midori64): input difference Delta6 is chosen so that, after SubCell, ShuffleCell and MixColumn of the first
round, the state difference equals the model's Delta5 with probability p (e.g. 3 cells with S-box transitions d -> a,
landing in one column as (a,a,a,0), which MixColumn maps to a single active cell). The trained model is applied
unchanged to the (r+1)-round ciphertext pairs. Per-pair statistic = the model's calibrated LLR; we accumulate mean and
variance of the LLR for real and random pairs (random key per pair) and report the Gaussian data complexity
N_G = ((z*s0 + z*s1)/(m1 - m0))^2 at alpha = beta = 1%, with a delta-method standard error of log2 N_G.
Usage: python -m scripts.prepend_eval <run_id> <rounds_eval> <delta_eval hi,lo> <log2_pairs_per_class> [label] [fixed_key_index]
With fixed_key_index, all pairs use one key drawn from a generator seeded with 50_000 + index (per-key evaluation).
Data seed: zlib.crc32 of (run_id, rounds, delta, label, key index); stored in the output. Records written before
commit "prepend_eval: deterministic seeds" used Python hash() (randomised per process) and are not bit-reproducible.
-> analysis/prepend_eval.jsonl"""
import sys, json, math, time, zlib
import numpy as np, torch
from scipy.stats import norm
from nd.model import GohrNet
from nd.data import n_words
from nd.ciphers import CIPHERS
from nd.midori_torch import MidoriTorch, delta_nibbles

Z = norm.ppf(0.99)

if __name__ == "__main__":
    rid, r, dstr, lg = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]); label = sys.argv[5] if len(sys.argv) > 5 else ""
    kidx = int(sys.argv[6]) if len(sys.argv) > 6 else None
    rec = next(json.loads(l) for l in open("results_v2/results.jsonl") if json.loads(l)["run_id"] == rid)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); c = CIPHERS["midori64"]; mt = MidoriTorch(dev)
    m = GohrNet(num_words=n_words(c, rec["rep"]), word_bits=32, depth=rec["depth"]).to(dev)
    m.load_state_dict(torch.load(f"results_v2/{rid}.pt", map_location=dev)); m.eval()
    a, b = rec["test"]["platt"]; dn = delta_nibbles(tuple(int(x, 16) for x in dstr.split(",")), dev)
    data_seed = zlib.crc32(f"{rid}|{r}|{dstr}|{label}|{kidx}".encode())
    gen = torch.Generator(device=dev); gen.manual_seed(data_seed)
    if kidx is not None:
        kg = torch.Generator(device=dev); kg.manual_seed(50_000 + kidx)
        K0 = torch.randint(0, 16, (1, 16), device=dev, generator=kg); K1 = torch.randint(0, 16, (1, 16), device=dev, generator=kg)
    S = {1: [0.0, 0.0, 0], 0: [0.0, 0.0, 0]}; correct = 0; chunk = 1 << 20; total = 1 << (lg + 1); t0 = time.time()
    ri = lambda n: torch.randint(0, 16, (n, 16), device=dev, generator=gen)
    with torch.no_grad():
        for _ in range(total // chunk):
            y = torch.arange(chunk, device=dev) % 2  # exactly balanced
            k0, k1, p0, rnd = ri(chunk), ri(chunk), ri(chunk), ri(chunk)
            if kidx is not None: k0, k1 = K0.expand(chunk, 16), K1.expand(chunk, 16)
            p1 = torch.where(y.unsqueeze(1) == 1, p0 ^ dn, rnd)
            c0, c1 = mt.encrypt(p0, k0, k1, r), mt.encrypt(p1, k0, k1, r)
            parts = {"pair": [c0, c1], "pair_diff": [c0, c1, c0 ^ c1], "diff": [c0 ^ c1]}[rec["rep"]]
            X = torch.cat([mt.bits(t) for t in parts], 1).float()
            llr = (a * torch.cat([m(X[i:i + 65536]) for i in range(0, chunk, 65536)]).double() + b)
            correct += int(((llr > 0).long() == y).sum())
            for cls in (0, 1):
                v = llr[y == cls]; S[cls][0] += float(v.sum()); S[cls][1] += float((v * v).sum()); S[cls][2] += len(v)
    mu, sd = {}, {}
    for cls in (0, 1):
        n = S[cls][2]; mu[cls] = S[cls][0] / n; sd[cls] = math.sqrt(S[cls][1] / n - mu[cls] ** 2)
    n = S[1][2]; dm = mu[1] - mu[0]; se_dm = math.sqrt((sd[0] ** 2 + sd[1] ** 2) / n)
    ng = ((Z * sd[0] + Z * sd[1]) / dm) ** 2 if dm > 0 else float("inf")
    out = dict(run_id=rid, model_rounds=rec["rounds"], model_delta=rec["delta"], eval_rounds=r, eval_delta=dstr, label=label, data_seed=data_seed, fixed_key_index=kidx,
               pairs_per_class=n, acc=correct / (2 * n), mean_llr_real=mu[1], mean_llr_rand=mu[0], sd_real=sd[1], sd_rand=sd[0],
               mean_diff=dm, mean_diff_se=se_dm, mean_diff_z=dm / se_dm, n_gauss=ng,
               log2_n_gauss=math.log2(ng) if dm > 0 else None, log2_n_gauss_se=(2 / math.log(2)) * se_dm / dm if dm > 0 else None,
               seconds=round(time.time() - t0, 1))
    print(json.dumps(out)); open("analysis/prepend_eval.jsonl", "a").write(json.dumps(out) + "\n")

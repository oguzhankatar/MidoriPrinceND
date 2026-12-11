"""Per-key bias of Yan et al.'s Midori64 DL distinguishers on the GPU (nd/midori_torch.py; same definitions as
scripts/dl_check_perkey.py, which runs on the CPU). For each fixed key: 2^lg plaintext pairs, eps_k = Pr[<O, dC> = 0] - 1/2.
Usage: python -m scripts.dl_perkey_gpu <rounds> <n_keys> <log2_pairs_per_key> -> analysis/dl_perkey_gpu_r<r>.json"""
import sys, json, math, time
import numpy as np, torch
from nd.midori_torch import MidoriTorch, _nibbles
from scripts.dl_check import YAN

if __name__ == "__main__":
    r, nk, lg = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); mt = MidoriTorch(dev); din, mask = YAN[r]
    dn = torch.tensor(_nibbles(din), dtype=torch.long, device=dev); mn = torch.tensor(_nibbles(mask), dtype=torch.long, device=dev)
    par = torch.tensor([bin(v).count("1") & 1 for v in range(16)], dtype=torch.long, device=dev)
    gen = torch.Generator(device=dev); gen.manual_seed(31_000 + r)
    chunk = 1 << 22; res = []; t0 = time.time()
    for k in range(nk):
        k0 = torch.randint(0, 16, (1, 16), device=dev, generator=gen); k1 = torch.randint(0, 16, (1, 16), device=dev, generator=gen)
        zeros = 0
        for _ in range((1 << lg) // chunk):
            p = torch.randint(0, 16, (chunk, 16), device=dev, generator=gen)
            dc = mt.encrypt(p, k0.expand(chunk, 16), k1.expand(chunk, 16), r) ^ mt.encrypt(p ^ dn, k0.expand(chunk, 16), k1.expand(chunk, 16), r)
            zeros += int((par[dc & mn].sum(1) % 2 == 0).sum())
        res.append(dict(k0=k0.tolist()[0], k1=k1.tolist()[0], eps=zeros / (1 << lg) - 0.5))
        print(k, res[-1]["eps"], round(time.time() - t0), flush=True)
    e = np.array([x["eps"] for x in res]); se = 0.5 / math.sqrt(1 << lg)
    s = dict(rounds=r, n_keys=nk, per_key_pairs=1 << lg, per_key_se=se, mean_signed=float(e.mean()),
             se_mean_signed=float(e.std(ddof=1) / math.sqrt(nk)), mean_abs=float(np.abs(e).mean()),
             log2_mean_abs=math.log2(np.abs(e).mean()), rms_minus_noise=math.sqrt(max((e ** 2).mean() - se ** 2, 0)),
             log2_rms_minus_noise=0.5 * math.log2(max((e ** 2).mean() - se ** 2, 1e-30)), frac_positive=float((e > 0).mean()),
             quantiles=[float(q) for q in np.quantile(e, [0, .1, .25, .5, .75, .9, 1])], seconds=round(time.time() - t0, 1))
    print(json.dumps(s)); json.dump(dict(summary=s, keys=res), open(f"analysis/dl_perkey_gpu_r{r}.json", "w"), indent=1)

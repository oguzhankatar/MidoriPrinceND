"""Fixed-key check of the K0[s13] effect on the six-round DL bias of Yan et al.

The key-averaged measurement (dl_keybits nibvals, nibble 13) gives a strong main effect of K0[s13], whereas the
one-value screening with four fixed base keys (dl_keybits nibflip) showed none. This script measures, for B random
fixed keys, eps with K0[s13] set to 0x0 and to 0xe (the two extreme key-averaged values) and reports the per-key
difference, its mean over keys (to compare with the key-averaged difference) and its spread over keys.
Usage: python -m scripts.dl_s13_fixed <B> <log2_pairs>
Output: analysis/dl_s13_fixed_r6.json"""
import sys, json, math, time, zlib, subprocess
import numpy as np
import torch
from scripts.dl_keybits import eps_nib, dev
from scripts.dl_check import YAN
from nd.midori_torch import _nibbles

if __name__ == "__main__":
    B, lg = int(sys.argv[1]), int(sys.argv[2]); n = 1 << lg; r = 6
    d, o = YAN[r]
    din = torch.tensor(_nibbles(d), device=dev); mask = torch.tensor(_nibbles(o), device=dev)
    gen = torch.Generator(device=dev); gen.manual_seed(zlib.crc32(("s13fixed " + " ".join(sys.argv[1:])).encode()))
    t0 = time.time(); rows = []
    for b in range(B):
        kk = torch.randint(0, 16, (1, 32), device=dev, generator=gen)
        e = {}
        for x in (0, 14):
            k2 = kk.clone(); k2[0, 13] = x
            e[x] = eps_nib(r, k2[:, :16], k2[:, 16:], n, gen, din, mask)
        rows.append(dict(key=[int(v) for v in kk[0].tolist()], eps_0=e[0], eps_e=e[14], diff=e[0] - e[14]))
        print(b, e[0], e[14], round(time.time() - t0), flush=True)
    se = 0.5 / math.sqrt(n); dd = np.array([x["diff"] for x in rows])
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    out = dict(rounds=r, B=B, pairs=n, se_eps=se, se_diff=se * math.sqrt(2), keys=rows,
               mean_diff=float(dd.mean()), sd_diff=float(dd.std(ddof=1)), se_mean_diff=float(dd.std(ddof=1) / math.sqrt(B)),
               n_abs_z_below_1=int((np.abs(dd) / (se * math.sqrt(2)) < 1).sum()),
               seconds=round(time.time() - t0, 1), git_commit=commit)
    json.dump(out, open("analysis/dl_s13_fixed_r6.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "keys"}))

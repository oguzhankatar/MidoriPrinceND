"""Additional fixed keys for the per-key moments of a statistic (GPU), with the protocol of scripts/empirical_n.py
(mode perkey): K further random keys, 2^log2_n pairs per class and key, per-key mean and SD of the statistic.
The keys are independent of those of the original perkey record (seed from the arguments with the prefix
"perkey_extra"). Written to a separate file so that scripts/mixture_n.py and its outputs are unchanged.
Usage: python -m scripts.perkey_extra <statistic> <rounds> <delta64 hex> <K> <log2_n> [cipher=prince]
-> analysis/perkey_extra.jsonl (combined with the original 32 keys by scripts/mixture_keys.py)"""
import sys, json, math, time, zlib, subprocess
import torch
import scripts.empirical_n as EN
from nd.midori_torch import _nibbles

if __name__ == "__main__":
    spec, r, d64, K, lg = EN.ARGS[0], int(EN.ARGS[1]), int(EN.ARGS[2], 16), int(EN.ARGS[3]), float(EN.ARGS[4])
    EN.DELTA = torch.tensor(_nibbles(d64), device=EN.dev)
    seed = zlib.crc32(("perkey_extra|" + EN.CIPHER + "|" + "|".join(EN.ARGS)).encode())
    gen = torch.Generator(device=EN.dev); gen.manual_seed(seed); t0 = time.time()
    f, meta = EN.make_stat(spec, r, gen)
    n = int(round(2 ** lg)); res = []
    for _ in range(K):
        k0, k1 = EN.ri(1, gen), EN.ri(1, gen); mom = {}
        for real in (True, False):
            s1 = s2 = 0.0; done = 0
            while done < n:
                m = min(EN.CH, n - done)
                v = EN.pair_stat(f, m, real, k0.expand(m, 16), k1.expand(m, 16), gen, r)
                s1 += float(v.sum()); s2 += float((v * v).sum()); done += m
            mu = s1 / n; mom[real] = (mu, math.sqrt(max(s2 / n - mu * mu, 0)))
        (m1, sd1), (m0, sd0) = mom[True], mom[False]; dm = m1 - m0
        se = math.sqrt((sd0 ** 2 + sd1 ** 2) / n)
        res.append(dict(k0="".join("%x" % x for x in k0[0].tolist()), k1="".join("%x" % x for x in k1[0].tolist()),
                        m1=m1, s1=sd1, m0=m0, s0=sd0, z=dm / se,
                        log2_NG=math.log2(((EN.Z * sd0 + EN.Z * sd1) / dm) ** 2) if dm > 0 else None))
        print(len(res), round(res[-1]["z"], 2), flush=True)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "nd", "scripts"], capture_output=True, text=True).stdout.strip())
    rec = dict(cipher=EN.CIPHER, statistic=spec, rounds=r, delta=hex(d64), mode="perkey_extra", seed=seed, **meta, K=K,
               n_per_class=n, keys=res, git_commit=commit, git_dirty=dirty, seconds=round(time.time() - t0, 1))
    open("analysis/perkey_extra.jsonl", "a").write(json.dumps(rec) + "\n")
    print(json.dumps({k: v for k, v in rec.items() if k != "keys"}))

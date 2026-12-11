"""Exact (floating-point) five-round DL bias of Yan et al. with RK_3[s9] = t fixed and all other round keys independent
and uniform, and with RK_0[s11] = k fixed (check against the exact values of scripts/dl_exact.py). The linear layer is taken
from nd/midori.py. Checked against the Monte Carlo record of scripts/dl_localize_cell.py RK3 9 26.
Usage: python scripts/dl_exact_cell.py -> analysis/dl_exact_rk3_r5.json"""
import numpy as np, sys, json
from itertools import product
sys.path.insert(0, ".")
from nd import midori as M
SB = [int(x) for x in M.SB]
par = lambda x: bin(x).count("1") & 1
def lin(cv):
    x = 0
    for j, v in enumerate(cv): x |= v << (60 - 4 * j)
    y = int(M.mix_column(M.shuffle_cell(np.array([x], dtype=np.uint64)))[0])
    return [(y >> (60 - 4 * j)) & 15 for j in range(16)]
FEED = {c: [] for c in range(16)}
for j in range(16):
    v = [0]*16; v[j] = 1; o = lin(v)
    for c in range(16):
        if o[c]: FEED[c].append(j)
DDT = np.array([[sum(1 for x in range(16) if SB[x]^SB[x^a]==b) for b in range(16)] for a in range(16)])/16.
J = np.zeros((16, 256))            # joint (b,y) index b*16+y given input diff a, uniform input
for a in range(16):
    for x in range(16): J[a, (SB[x]^SB[x^a])*16 + SB[x]] += 1/16
H4 = np.array([[(-1)**par(i&j) for j in range(16)] for i in range(16)]); H8 = np.array([[(-1)**par(i&j) for j in range(256)] for i in range(256)])
xc = lambda p, q: H4 @ ((H4 @ p) * (H4 @ q)) / 16
xc8 = lambda ps: H8 @ np.prod([H8 @ p for p in ps], axis=0) / 256
SIGN = np.array([[(-1)**par(5 & (SB[z]^SB[z^e])) for z in range(16)] for e in range(16)])  # [e][z]
def final(o, cache={}):
    key = tuple(o)
    if key in cache: return cache[key]
    d3 = lin(o); per = []
    for c4 in FEED[9]:
        pin = np.eye(16)[0]
        for c3 in FEED[c4]: pin = xc(pin, DDT[d3[c3]])
        per.append(pin @ J)
    ew = xc8(per).reshape(16, 16)      # [e][w]
    # eps for each t: sum_e,w p(e,w) * 0.5 * SIGN[e][w^t]
    r = np.array([0.5 * sum(ew[e, w] * SIGN[e, w ^ t] for e in range(16) for w in range(16) if ew[e, w] > 1e-15) for t in range(16)])
    cache[key] = r; return r
A = 0xa
Y = {d: [SB[x] for x in range(16) if SB[x]^SB[x^A]==d] for d in (5, 10, 13, 15)}
def run(k=None):
    tot = np.zeros(16)
    for d3_, d9_, d12_ in product(Y, repeat=3):
        pre = [0]*16; pre[3], pre[9], pre[12] = d3_, d9_, d12_
        d1 = lin(pre); ys = {3: Y[d3_], 9: Y[d9_], 12: Y[d12_]}
        vd = np.zeros(16)
        for a, b, c in product(*[ys[s] for s in FEED[11] if pre[s]]): vd[a^b^c] += 1/64
        per = []
        cells = [c for c in range(16) if d1[c]]
        for c in cells:
            if c == 11 and k is not None:
                o = np.zeros(16)
                for v in range(16):
                    z = v ^ k; o[SB[z]^SB[z^d1[c]]] += vd[v]
                per.append(o)
            else: per.append(DDT[d1[c]])
        for combo in product(*[np.nonzero(p)[0] for p in per]):
            p = np.prod([per[i][b] for i, b in enumerate(combo)]) / 64
            o = [0]*16
            for c, b in zip(cells, combo): o[c] = int(b)
            tot += p * final(o)
    return tot
if __name__ == "__main__":
    import subprocess
    r = run()
    chk = {"%x" % k: float(run(k).mean() * 2**27) for k in (0, 1, 2, 5, 7)}
    out = dict(rounds=5, cell="RK_3[s9]", eps=r.tolist(), mean=float(r.mean()), sd=float(r.std()), mean_times_2_27=float(r.mean() * 2**27),
               check_rk0_s11_times_2_27=chk, git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    json.dump(out, open("analysis/dl_exact_rk3_r5.json", "w"), indent=1)
    print(json.dumps(out))

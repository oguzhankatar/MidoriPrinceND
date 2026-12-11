"""Mechanism of the K0[s11] dependence of the five-round DL bias of Yan et al. (GPU + exact tables)

Input difference 0xa in s3, s9, s12; ShuffleCell moves the three cells to s9, s8, s10 (column 2). If the three S-box
output differences are equal (delta, delta, delta), MixColumn leaves the single difference delta in s11 ("conforming"
pair), and the value of s11 before the round key, v = y8 xor y9 xor y10, is the XOR of three S-box outputs restricted
to Y_delta = {S(x) : S(x) xor S(x xor 0xa) = delta}, hence not uniform. It meets RK_0[s11] = K0[s11] xor alpha_0[s11]
and enters the second S-box layer. Model:
    eps(k) = c + sum_delta p_delta sum_v P(v | delta) beta(S(v xor k) xor S(v xor k xor delta))         (*)
with p_delta = (DDT[a][delta] / 16)^3, P(v | delta) exact (convolution), beta(d2) the DL bias of the remaining rounds
when the only difference after the second S-box layer is d2 in s11 (simulated; independent of the key), and c the
contribution of non-conforming pairs. Checks: (i) simulated eps split into conforming / non-conforming pairs for each
value of RK_0[s11] (independent random round keys otherwise); (ii) prediction (*) against the measured function.
Usage: python -m scripts.dl_mechanism <log2_pairs_beta> <log2_pairs_split> -> analysis/dl_mechanism_r5.json"""
import sys, json, math, time, zlib, subprocess
import numpy as np, torch
from nd.midori_torch import MidoriTorch, _nibbles
from scripts.dl_check import YAN
from scripts.dl_localize import enc, PAR

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); mt = MidoriTorch(dev)
SB = [0xc, 0xa, 0xd, 0x3, 0xe, 0xb, 0xf, 0x7, 0x8, 0x9, 0x1, 0x5, 0x0, 0x2, 0x4, 0x6]
CH = 1 << 22
A = 0xa


def exact_tables():
    ddt = np.zeros((16, 16), int)
    for x in range(16):
        for a in range(16):
            ddt[a, SB[x] ^ SB[x ^ a]] += 1
    pv = {}
    for d in range(1, 16):
        Y = [SB[x] for x in range(16) if SB[x] ^ SB[x ^ A] == d]
        if not Y:
            continue
        p1 = np.zeros(16);
        for y in Y: p1[y] += 1 / len(Y)
        conv = lambda p, q: np.array([sum(p[i] * q[i ^ j] for i in range(16)) for j in range(16)])
        pv[d] = conv(conv(p1, p1), p1)
    return ddt, pv


def beta(d2, n, gen, mask):
    """DL bias when the only difference after the second S-box layer is d2 in s11 (values uniform, keys random)."""
    z = 0; m = max(1, n // CH)
    for _ in range(m):
        ri = lambda: torch.randint(0, 16, (CH, 16), device=dev, generator=gen)
        s = ri(); s2 = s.clone(); s2[:, 11] ^= d2
        wk = ri(); rks = [ri() for _ in range(3)]
        outs = []
        for t in (s, s2):
            u = t[:, mt.shuf]
            v = u.view(-1, 4, 4); u = (v ^ v[:, :, 0:1] ^ v[:, :, 1:2] ^ v[:, :, 2:3] ^ v[:, :, 3:4]).reshape(-1, 16)
            u = u ^ rks[0]                                                     # RK_1 (end of round 2)
            u = mt.sb[u][:, mt.shuf]                                           # round 3
            v = u.view(-1, 4, 4); u = (v ^ v[:, :, 0:1] ^ v[:, :, 1:2] ^ v[:, :, 2:3] ^ v[:, :, 3:4]).reshape(-1, 16)
            u = u ^ rks[1]                                                     # RK_2
            u = mt.sb[u][:, mt.shuf]                                           # round 4
            v = u.view(-1, 4, 4); u = (v ^ v[:, :, 0:1] ^ v[:, :, 1:2] ^ v[:, :, 2:3] ^ v[:, :, 3:4]).reshape(-1, 16)
            u = u ^ rks[2]                                                     # RK_3
            outs.append(mt.sb[u] ^ wk)                                         # final SubCell, WK
        dc = outs[0] ^ outs[1]
        z += int((PAR[dc & mask].sum(1) % 2 == 0).sum())
    return z / (m * CH) - 0.5


def split(x, n, gen, din, mask):
    """eps for RK_0[s11] = x, other round keys independent random, split into conforming / non-conforming pairs."""
    zc = nc = zn = nn = 0; m = max(1, n // CH)
    for _ in range(m):
        ri = lambda: torch.randint(0, 16, (CH, 16), device=dev, generator=gen)
        wk, rks = ri(), [ri() for _ in range(4)]; rks[0][:, 11] = x
        p = ri(); p2 = p ^ din
        # difference after round 1 (before RK_0): conforming if only s11 is active
        r1 = []
        for t in (p, p2):
            u = mt.sb[t ^ wk][:, mt.shuf]
            v = u.view(-1, 4, 4); r1.append((v ^ v[:, :, 0:1] ^ v[:, :, 1:2] ^ v[:, :, 2:3] ^ v[:, :, 3:4]).reshape(-1, 16))
        dd = r1[0] ^ r1[1]
        conf = (dd[:, 11] != 0) & ((dd != 0).sum(1) == 1)
        dc = enc(p, wk, rks) ^ enc(p2, wk, rks)
        ok = PAR[dc & mask].sum(1) % 2 == 0
        zc += int((ok & conf).sum()); nc += int(conf.sum()); zn += int((ok & ~conf).sum()); nn += int((~conf).sum())
    return zc / nc - 0.5, nc, zn / nn - 0.5, nn


if __name__ == "__main__":
    lgb, lgs = int(sys.argv[1]), int(sys.argv[2])
    d, o = YAN[5]
    din = torch.tensor(_nibbles(d), device=dev); mask = torch.tensor(_nibbles(o), device=dev)
    gen = torch.Generator(device=dev); gen.manual_seed(zlib.crc32(f"dl_mechanism|{lgb}|{lgs}".encode())); t0 = time.time()
    ddt, pv = exact_tables()
    p_d = {dl: (ddt[A, dl] / 16) ** 3 for dl in pv}
    b = [0.0] + [beta(d2, 1 << lgb, gen, mask) for d2 in range(1, 16)]
    print("beta x1e3", [round(v * 1e3, 3) for v in b], round(time.time() - t0), flush=True)
    pred = []
    for k in range(16):
        s = 0.0
        for dl, P in pv.items():
            s += p_d[dl] * sum(P[v] * b[SB[v ^ k] ^ SB[v ^ k ^ dl]] for v in range(16))
        pred.append(s)
    sp = [split(x, 1 << lgs, gen, din, mask) for x in range(16)]
    print("split", [(round(a * 1e3, 2), round(c * 1e3, 3)) for a, _, c, _ in sp], round(time.time() - t0), flush=True)
    meas = json.load(open("analysis/dl_localize_r5.json"))["targets"]["RK0"]["eps"]
    pc = sum(p_d.values())
    # conforming part of the measurement: p_conf * eps_conf(x); prediction (*) without c
    conf_part = [pc * a for a, _, _, _ in sp]
    rec = dict(rounds=5, ddt_row_a=ddt[A].tolist(), p_delta={str(k): v for k, v in p_d.items()}, p_conf=pc,
               P_v_given_delta={str(k): v.tolist() for k, v in pv.items()}, beta=b, beta_pairs=1 << lgb,
               predicted_conforming_part=pred, split=[dict(eps_conf=a, n_conf=nc_, eps_nonconf=c, n_nonconf=nn_) for a, nc_, c, nn_ in sp],
               measured_conforming_part=conf_part, measured_RK0=meas, split_pairs=1 << lgs, seconds=round(time.time() - t0, 1),
               git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    json.dump(rec, open("analysis/dl_mechanism_r5.json", "w"), indent=1)
    print("p_conf", pc)
    for k in range(16):
        print(k, "pred", round(pred[k] * 1e3, 3), "meas conf part", round(conf_part[k] * 1e3, 3), "nonconf eps", round(sp[k][2] * 1e3, 3),
              "RK0 total", round(meas[k] * 1e3, 3))

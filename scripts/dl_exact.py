"""Exact five-round DL bias of Yan et al. as a function of RK_0[s11] (CPU, exact rationals).

Model: independent uniform round keys (WK, RK_1, RK_2, RK_3 and all cells of RK_0 except s11, which is fixed to k).
Round 1: the input difference 0xa in s3, s9, s12 gives S-box output differences (d3, d9, d12) in {5, a, d, f}^3, each
with probability 1/4 (DDT row a), and the S-box outputs y are uniform on Y_d = {S(x): S(x) xor S(x xor a) = d}.
ShuffleCell moves s9, s3, s12 to s8, s9, s10 (column 2); MixColumn gives the differences of s8..s11 and the value of
s11, v = y8 xor y9 xor y10 (s11's own input is inactive). From round 2 on every S-box input is the XOR of an
independent uniform key cell with the state, except s11 in round 2 whose input is v xor k; the propagation of
differences is therefore Markov with the exact difference distribution table, and the bias is
    eps(k) = 1/2 * E[ (-1)^{<0x5, S(z) xor S(z xor e)>} ] = 1/2 * sum_e P_k(e) DLCT[e][5] / 16,
where e is the input difference of the final S-box in s9 (the output mask 0x5 is on s9). The final S-box input
difference in s9 is the XOR of the round-4 S-box output differences in the cells that ShuffleCell moves into column 2
(other than s9's own position), and each of those is the XOR of three round-3 S-box outputs; XOR-convolutions are used.
Output: analysis/dl_exact_r5.json (eps(k) as fractions and floats, the conforming part, the tail beta(d2))
Usage: python scripts/dl_exact.py"""
import json, subprocess
from fractions import Fraction as Fr
from itertools import product

SB = [0xc, 0xa, 0xd, 0x3, 0xe, 0xb, 0xf, 0x7, 0x8, 0x9, 0x1, 0x5, 0x0, 0x2, 0x4, 0x6]
SHUF = [0, 10, 5, 15, 14, 4, 11, 1, 9, 3, 12, 6, 7, 13, 2, 8]       # new[dst] = old[SHUF[dst]]
MASK_CELL, MASK = 9, 0x5
par = lambda x: bin(x).count("1") & 1
DDT = [[sum(1 for x in range(16) if SB[x] ^ SB[x ^ a] == b) for b in range(16)] for a in range(16)]
DLCT = [[sum((-1) ** par(l & (SB[x] ^ SB[x ^ e])) for x in range(16)) for l in range(16)] for e in range(16)]
ONE = [Fr(1)] + [Fr(0)] * 15


def xconv(p, q):
    r = [Fr(0)] * 16
    for i in range(16):
        if p[i]:
            for j in range(16):
                if q[j]:
                    r[i ^ j] += p[i] * q[j]
    return r


def sbox_out(pin):
    """Distribution of the S-box output difference for an input-difference distribution (uniform values)."""
    r = [Fr(0)] * 16
    for a in range(16):
        if pin[a]:
            for b in range(16):
                if DDT[a][b]:
                    r[b] += pin[a] * Fr(DDT[a][b], 16)
    return r


def shuffle_mix(diff):
    """Linear layer on a 16-cell difference vector: ShuffleCell then MixColumn."""
    u = [diff[SHUF[d]] for d in range(16)]
    out = [0] * 16
    for c in range(4):
        col = u[4 * c:4 * c + 4]; t = col[0] ^ col[1] ^ col[2] ^ col[3]
        for i in range(4):
            out[4 * c + i] = t ^ col[i]
    return out


def sources(cell):
    """Cells of the previous S-box layer whose outputs XOR into `cell` after ShuffleCell + MixColumn."""
    c = cell // 4
    return [SHUF[4 * c + i] for i in range(4) if 4 * c + i != cell]


R4 = sources(MASK_CELL)                       # round-4 S-box cells feeding the final S-box in s9
R3 = {c: sources(c) for c in R4}              # round-3 S-box cells feeding each of them


def tail_from_round2_out(dist2):
    """dist2: list of (prob, 16-cell round-2 S-box output difference). Returns eps contribution (exact)."""
    eps = Fr(0)
    for p, d2 in dist2:
        d3in = shuffle_mix(d2)                  # round-3 S-box input differences (key cells uniform)
        pe = ONE
        for c4 in R4:
            pin4 = ONE
            for c3 in R3[c4]:
                pin4 = xconv(pin4, sbox_out([Fr(int(d3in[c3] == a)) for a in range(16)]))
            pe = xconv(pe, sbox_out(pin4))
        eps += p * Fr(1, 2) * sum(pe[e] * Fr(DLCT[e][MASK], 16) for e in range(16))
    return eps


def round2_dist(d1, vdist, k):
    """Round-2 S-box output difference distribution: cells of d1 active; s11 input value distribution vdist (xor k)."""
    per = []
    for c in range(16):
        a = d1[c]
        if a == 0:
            per.append([(Fr(1), 0)])
        elif c == 11:
            o = {}
            for v in range(16):
                if vdist[v]:
                    z = v ^ k; b = SB[z] ^ SB[z ^ a]; o[b] = o.get(b, Fr(0)) + vdist[v]
            per.append([(q, b) for b, q in o.items()])
        else:
            per.append([(Fr(DDT[a][b], 16), b) for b in range(16) if DDT[a][b]])
    out = {}
    for combo in product(*per):
        p = Fr(1); d = [0] * 16
        for c, (q, b) in enumerate(combo):
            p *= q; d[c] = b
        out[tuple(d)] = out.get(tuple(d), Fr(0)) + p
    return [(p, list(d)) for d, p in out.items()]


if __name__ == "__main__":
    A = 0xa
    Y = {d: [SB[x] for x in range(16) if SB[x] ^ SB[x ^ A] == d] for d in range(16) if DDT[A][d]}
    res_total, res_conf = [], []
    beta = {}
    for k in range(16):
        tot = conf = Fr(0)
        for d3, d9, d12 in product(Y, repeat=3):
            p = Fr(DDT[A][d3] * DDT[A][d9] * DDT[A][d12], 16 ** 3)
            pre = [0] * 16; pre[3], pre[9], pre[12] = d3, d9, d12
            d1 = shuffle_mix(pre)                                        # round-1 output differences
            vdist = [Fr(0)] * 16                                         # value of s11 after round 1
            src = [SHUF[4 * 2 + i] for i in range(3)]                    # cells moved to s8, s9, s10
            dd = {3: d3, 9: d9, 12: d12}
            for ys in product(*[Y[dd[s]] for s in src]):
                vdist[ys[0] ^ ys[1] ^ ys[2]] += Fr(1, 64)
            e = tail_from_round2_out(round2_dist(d1, vdist, k))
            tot += p * e
            if sum(1 for c in range(16) if d1[c]) == 1 and d1[11]:
                conf += p * e
        res_total.append(tot); res_conf.append(conf)
        print(k, tot, float(tot), "conforming", conf, float(conf), flush=True)
    for d2 in range(1, 16):
        st = [0] * 16; st[11] = d2
        beta[d2] = tail_from_round2_out([(Fr(1), st)])
    rec = dict(model="independent round keys; RK_0[s11] = k", eps=[str(x) for x in res_total], eps_float=[float(x) for x in res_total],
               eps_conforming=[str(x) for x in res_conf], eps_conforming_float=[float(x) for x in res_conf],
               beta={str(d): str(b) for d, b in beta.items()}, beta_float={str(d): float(b) for d, b in beta.items()},
               round4_cells=R4, round3_cells=R3,
               git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    json.dump(rec, open("analysis/dl_exact_r5.json", "w"), indent=1)
    print("beta", {d: str(b) for d, b in beta.items()})

"""Classical output-difference (truncated / multiple-differential) distinguishers for Midori64 on the common scale.

With a random key per pair and a final key addition, a ciphertext pair carries its information only through
D = C xor C' (C alone is uniform), so the optimal pair statistic is log P_real(D) / P_random(D). The full 64-bit
distribution cannot be estimated, so we use classical projections of D, each estimated on one sample of real pairs and
evaluated on an independent sample (random pairs: D uniform):
  cell_best   log(16 p_j(D_j)) for the single cell j with the largest estimated capacity
  cells_nb    sum_j log(16 p_j(D_j))                 (product of the 16 cell marginals, multiple differentials)
  activity    log(P_real(a) / P_rand(a)), a = (D_j != 0)_j, 16-bit activity pattern (truncated differential);
              P_rand(a) = prod (15/16 or 1/16)
  cols_nb     sum_c log(2^16 q_c(D_column c))         (product of the four 16-bit column distributions)
  col_best    log(2^16 q_c(D_column c)) for the single best column
Counts use Jeffreys smoothing (+0.5). Gaussian N_G for 1% error rates (alpha = beta = 0.01).
Mode "prefix": statistics estimated at 5 rounds with dA, evaluated on 6-round pairs with Delta6 (classical counterpart
of the neural prefix distinguisher).
Cipher: Midori64 (default) or PRINCE (option cipher=prince; rounds = S-box layers). log2_est may be fractional
(e.g. 23.25 = 10^7 pairs, the training budget of the networks).
Usage: python -m scripts.classical_baselines <rounds> <delta64 hex> <log2_est> <log2_eval> [prefix] [cipher=prince]
-> analysis/classical_baselines.jsonl"""
import sys, json, math, time, zlib, subprocess
import numpy as np, torch
from scipy.stats import norm
from nd.midori_torch import MidoriTorch, _nibbles
from nd.prince_torch import PrinceTorch

Z = norm.ppf(0.99)
dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CIPHER = "prince" if "cipher=prince" in sys.argv else "midori64"
mt = PrinceTorch(dev) if CIPHER == "prince" else MidoriTorch(dev)
CH = 1 << 22


def pairs(n, r, dn, real, gen):
    ri = lambda: torch.randint(0, 16, (n, 16), device=dev, generator=gen)
    k0, k1, p0 = ri(), ri(), ri()
    p1 = p0 ^ dn if real else ri()
    return mt.encrypt(p0, k0, k1, r) ^ mt.encrypt(p1, k0, k1, r)       # (n,16) nibbles of D


def col_index(D, c):
    return D[:, 4 * c] * 4096 + D[:, 4 * c + 1] * 256 + D[:, 4 * c + 2] * 16 + D[:, 4 * c + 3]


def chunks(n):
    return [CH] * (n // CH) + ([n % CH] if n % CH else [])


W = torch.tensor([1 << (15 - j) for j in range(16)], device=dev)


def estimate(r, dn, n, gen):
    cell = torch.zeros(16, 16, dtype=torch.float64, device=dev)
    col = torch.zeros(4, 65536, dtype=torch.float64, device=dev)
    act = torch.zeros(65536, dtype=torch.float64, device=dev)
    for m in chunks(n):
        D = pairs(m, r, dn, True, gen)
        for j in range(16):
            cell[j] += torch.bincount(D[:, j], minlength=16).double()
        for c in range(4):
            col[c] += torch.bincount(col_index(D, c), minlength=65536).double()
        act += torch.bincount(((D != 0).long() * W).sum(1), minlength=65536).double()
    pc = (cell + 0.5) / (cell.sum(1, keepdim=True) + 8.0)
    qc = (col + 0.5) / (col.sum(1, keepdim=True) + 32768.0)
    pa = (act + 0.5) / (act.sum() + 32768.0)
    bits = ((torch.arange(65536, device=dev).unsqueeze(1) >> torch.arange(15, -1, -1, device=dev)) & 1).double()
    pr = torch.exp((bits * math.log(15 / 16) + (1 - bits) * math.log(1 / 16)).sum(1))
    capc = 16 * ((pc - 1 / 16) ** 2).sum(1); capq = 65536 * ((qc - 1 / 65536) ** 2).sum(1)
    return dict(lc=torch.log(16 * pc), lq=torch.log(65536 * qc), la=torch.log(pa / pr),
                jbest=int(torch.argmax(capc)), cbest=int(torch.argmax(capq)),
                cap_cells=capc.tolist(), cap_cols=capq.tolist(), n_est=n)


def stats(E, D):
    ar = torch.arange(D.shape[0], device=dev)
    cells = torch.stack([E["lc"][j][D[:, j]] for j in range(16)], 1)
    cols = torch.stack([E["lq"][c][col_index(D, c)] for c in range(4)], 1)
    return {"cell_best": cells[:, E["jbest"]], "cells_nb": cells.sum(1),
            "activity": E["la"][((D != 0).long() * W).sum(1)],
            "cols_nb": cols.sum(1), "col_best": cols[:, E["cbest"]]}


def evaluate(E, r, dn, n, gen):
    acc = {}
    for real in (True, False):
        S = {}
        for _ in range(max(1, n // CH)):
            for k, v in stats(E, pairs(CH, r, dn, real, gen)).items():
                s = S.setdefault(k, [0.0, 0.0, 0])
                s[0] += float(v.sum()); s[1] += float((v * v).sum()); s[2] += v.numel()
        acc[real] = S
    out = {}
    for k in acc[True]:
        n1 = acc[True][k][2]
        m1 = acc[True][k][0] / n1; s1 = math.sqrt(max(acc[True][k][1] / n1 - m1 * m1, 0))
        m0 = acc[False][k][0] / n1; s0 = math.sqrt(max(acc[False][k][1] / n1 - m0 * m0, 0))
        dm = m1 - m0; se = math.sqrt((s0 ** 2 + s1 ** 2) / n1)
        ng = ((Z * s0 + Z * s1) / dm) ** 2 if dm > 0 else float("inf")
        out[k] = dict(m1=m1, s1=s1, m0=m0, s0=s0, z=dm / se if se > 0 else None,
                      log2N=math.log2(ng) if dm > 0 else None, log2N_se=(2 / math.log(2)) * se / dm if dm > 0 else None)
    return out


if __name__ == "__main__":
    r, d64, lge, lgv = int(sys.argv[1]), int(sys.argv[2], 16), float(sys.argv[3]), int(sys.argv[4])
    prefix = "prefix" in sys.argv[5:]
    tagc = "" if CIPHER == "midori64" else "|prince"
    seed = zlib.crc32(f"classical|{r}|{d64:x}|{lge:g}|{lgv}|{prefix}{tagc}".encode())
    gen = torch.Generator(device=dev); gen.manual_seed(seed); t0 = time.time()
    dn = torch.tensor(_nibbles(d64), device=dev)
    if prefix:            # estimate at 5 rounds with dA, evaluate at 6 rounds with Delta6
        E = estimate(5, torch.tensor(_nibbles(0xa), device=dev), int(round(2 ** lge)), gen)
        res = evaluate(E, 6, dn, 1 << lgv, gen)
    else:
        E = estimate(r, dn, int(round(2 ** lge)), gen)
        res = evaluate(E, r, dn, 1 << lgv, gen)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    rec = dict(cipher=CIPHER, rounds=r, delta=hex(d64), prefix=prefix, n_est=E["n_est"], n_eval_per_class=max(1, (1 << lgv) // CH) * CH,
               seed=seed, git_commit=commit, best_cell=E["jbest"], best_col=E["cbest"],
               cap_cells=E["cap_cells"], cap_cols=E["cap_cols"], stats=res, seconds=round(time.time() - t0, 1))
    print(json.dumps({k: (v if k not in ("cap_cells", "cap_cols") else None) for k, v in rec.items()}))
    open("analysis/classical_baselines.jsonl", "a").write(json.dumps(rec) + "\n")

"""Do the networks use the column differences that are impossible for real pairs? (GPU; post hoc, round 11)

Five rounds of Midori64 with Delta_A. The impossible column values are those of analysis/zero_cols.jsonl (Delta_A,
2^24 pairs; proved impossible by scripts/zero_cols.py). Every statistic is measured with the protocol of
scripts/empirical_n.py (mode emp: T trials per class, one fresh random key per trial, N_emp at alpha = beta = 1%,
bootstrap interval) under two random classes on the same real trials:
  random   (P, P') with P' uniform, as in the other evaluations;
  avoid    the same, but random pairs whose output difference hits an impossible value in any column are rejected
           and replaced (per trial, in order of generation), so the random class never hits them.
If a statistic draws its advantage from these values, its N_emp rises under "avoid"; if not, it stays.
Statistics, all on the same pairs: the nine successful ten-block pair networks with Delta_A (tag main), the three
pair-and-difference networks (tag grid_pairdiff), and the equal-budget classical statistics of the combination
records (tables from 4*10^6 real pairs, logistic weights fitted on 10^6 real and 10^6 random pairs) with smoothed
(jeffreys) and with regularised (regemp) tables: col4, activity pattern, combination of the four column terms and the
activity pattern. The tables and weights are rebuilt with the seeds of those records (same code), so they equal them.
In addition, the mean statistic of real pairs and of random pairs that hit and that avoid the impossible values
(2^24 random pairs, one fresh key per pair).
Usage: python -m scripts.avoid_eval <T> <Nmin> <Nmax> [out=<file>] -> analysis/avoid_eval.jsonl (or <file>)"""
import sys, json, math, time, zlib, subprocess
import numpy as np, torch
import scripts.empirical_n as EN
import scripts.classical_baselines as CB
import scripts.classical_rev as CR
from nd.midori_torch import _nibbles

dev = EN.dev
R5 = 5
D64 = 0xa


def impossible_table():
    z = [q for q in map(json.loads, open("analysis/zero_cols.jsonl", encoding="utf-8"))
         if q["cipher"] == "midori64" and q["delta"] == "0xa" and q["rounds"] == 5 and q.get("zeros_equal_impossible")][-1]
    imp = torch.zeros(4, 65536, dtype=torch.bool, device=dev)
    for c in range(4):
        for h in z["zero_values"][str(c)]:
            imp[c, int(h, 16)] = True
    return imp


IMP = None


def hits(D):
    return torch.stack([IMP[c][CB.col_index(D, c)] for c in range(4)], 1).any(1)


def networks():
    emp = [json.loads(l) for l in open("analysis/empirical_n.jsonl", encoding="utf-8")]
    ids = []
    for tag in ("main", "grid_pairdiff"):
        sel = [e for e in emp if e.get("mode") == "emp" and e.get("rounds") == 5 and e.get("delta") == "0xa"
               and e.get("statistic", "").startswith("neural:") and e.get("tag") == tag
               and e.get("cipher", "midori64") == "midori64" and (tag != "main" or e.get("rep") == "pair")]
        for e in sel:
            rid = e["statistic"].split(":")[1]
            if rid not in ids:
                ids.append(rid)
    return ids


def classical(est):
    """Rebuild the tables and logistic weights of the equal-budget combination record of estimator est."""
    CR.EST = est
    seed = zlib.crc32(f"rev|combo|midori64|{R5}|{D64:x}|equal|{est}".encode())
    gen = torch.Generator(device=dev); gen.manual_seed(seed)
    Tb = CR.tables(R5, EN.DELTA, 4_000_000, gen)
    F = {}
    for real in (True, False):
        F[real] = torch.cat([torch.cat([c, a.unsqueeze(1)], 1)
                             for c, a in (CR.features(Tb, CB.pairs(m, R5, EN.DELTA, real, gen)) for m in CB.chunks(1_000_000))])
    w5, info = CR.fit_logistic(F[True], F[False])
    fs = {f"{est}:cols_nb": lambda D: CR.features(Tb, D)[0].sum(1),
          f"{est}:activity": lambda D: CR.features(Tb, D)[1],
          f"{est}:combo5": lambda D: (torch.cat([CR.features(Tb, D)[0], CR.features(Tb, D)[1].unsqueeze(1)], 1) * w5).sum(1)}
    return fs, dict(seed=seed, choice=Tb["choice"], weights_raw=info["weights_raw"])


def trial_sums(fs, T, grid, cls, gen):
    """{name: (T, len(grid))} cumulative sums; cls in real / random / avoid; all statistics on the same pairs."""
    Nmax = grid[-1]; out = {k: np.zeros((T, len(grid))) for k in fs}
    gi = torch.tensor(grid, device=dev) - 1
    M = Nmax + max(64, Nmax // 50) if cls == "avoid" else Nmax
    per = max(1, EN.CH // M)
    nrej = 0
    for t0 in range(0, T, per):
        nt = min(per, T - t0)
        k0, k1 = EN.ri(nt, gen), EN.ri(nt, gen)
        K0 = k0.repeat_interleave(M, 0); K1 = k1.repeat_interleave(M, 0)
        p0 = EN.ri(nt * M, gen); p1 = p0 ^ EN.DELTA if cls == "real" else EN.ri(nt * M, gen)
        c0, c1 = EN.mt.encrypt(p0, K0, K1, R5), EN.mt.encrypt(p1, K0, K1, R5)
        if cls == "avoid":
            bad = hits(c0 ^ c1).view(nt, M)
            assert int((~bad).sum(1).min()) >= Nmax
            order = torch.argsort(bad.to(torch.int8), dim=1, stable=True)[:, :Nmax]      # first Nmax valid pairs per trial
            idx = (order + torch.arange(nt, device=dev).unsqueeze(1) * M).reshape(-1)
            nrej += int(torch.gather(bad, 1, order).sum())
            c0, c1 = c0[idx], c1[idx]
        D = c0 ^ c1
        for k, (kind, f) in fs.items():
            v = (f(c0, c1) if kind == "pair" else f(D)).double().view(nt, Nmax)
            out[k][t0:t0 + nt] = torch.cumsum(v, 1)[:, gi].cpu().numpy()
    assert nrej == 0
    return out


def summarise(R, Q, grid, T, seed, k):
    n_hat, g, miss = EN.nemp(R, Q, grid, False)
    rng = np.random.default_rng(seed + zlib.crc32(k.encode())); boots = []
    for _ in range(200):
        i = rng.integers(0, T, T); j = rng.integers(0, T, T)
        boots.append(EN.nemp(R[i], Q[j], grid, False)[0])
    boots = np.array(boots); boots = boots[np.isfinite(boots)]
    return dict(log2_N_emp=math.log2(n_hat) if n_hat == n_hat else None,
                log2_N_emp_ci95=[float(np.log2(np.quantile(boots, 0.025))), float(np.log2(np.quantile(boots, 0.975)))]
                if len(boots) > 10 else None)


if __name__ == "__main__":
    T, Nmin, Nmax = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    t_start = time.time()
    EN.DELTA = torch.tensor(_nibbles(D64), device=dev)
    IMP = impossible_table()
    fs, meta = {}, {}
    for rid in networks():
        f, m = EN.make_stat("neural:" + rid, R5, None)
        fs["neural:" + rid] = ("pair", f); meta["neural:" + rid] = m
    for est in ("jeffreys", "regemp"):
        g, m = classical(est)
        for k, f in g.items():
            fs[k] = ("diff", f)
        meta[est] = m
    print(len(fs), "statistics", flush=True)
    seed = zlib.crc32(f"avoid_eval|{T}|{Nmin}|{Nmax}".encode())
    gen = torch.Generator(device=dev); gen.manual_seed(seed)
    grid = CR.grid_of(Nmin, Nmax)
    S = {cls: trial_sums(fs, T, grid, cls, gen) for cls in ("real", "random", "avoid")}
    res = {k: {cls: summarise(S["real"][k], S[cls][k], grid, T, seed, k + cls) for cls in ("random", "avoid")} for k in fs}
    # mean statistic of real pairs and of random pairs that hit / avoid the impossible values
    n = 1 << (24 if T >= 1000 else 20); acc = {k: {c: [0.0, 0] for c in ("real", "hit", "avoid")} for k in fs}
    for m in CB.chunks(n):
        for real in (True, False):
            k0, k1 = EN.ri(m, gen), EN.ri(m, gen); p0 = EN.ri(m, gen)
            p1 = p0 ^ EN.DELTA if real else EN.ri(m, gen)
            c0, c1 = EN.mt.encrypt(p0, k0, k1, R5), EN.mt.encrypt(p1, k0, k1, R5); D = c0 ^ c1
            h = hits(D)
            for k, (kind, f) in fs.items():
                v = (f(c0, c1) if kind == "pair" else f(D)).double()
                for c, sel in ((("real", torch.ones_like(h)),) if real else (("hit", h), ("avoid", ~h))):
                    acc[k][c][0] += float(v[sel].sum()); acc[k][c][1] += int(sel.sum())
    means = {k: {c: (a[0] / a[1] if a[1] else None) for c, a in v.items()} for k, v in acc.items()}
    counts = {c: acc[next(iter(fs))][c][1] for c in ("real", "hit", "avoid")}
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "nd", "scripts"], capture_output=True, text=True).stdout.strip())
    rec = dict(cipher="midori64", rounds=R5, delta=hex(D64), T=T, grid=[grid[0], grid[-1]], seed=seed, stats=res,
               means=means, mean_counts=counts, meta=meta, git_commit=commit, git_dirty=dirty,
               seconds=round(time.time() - t_start, 1))
    out = next((a[4:] for a in sys.argv[1:] if a.startswith("out=")), "analysis/avoid_eval.jsonl")
    open(out, "a").write(json.dumps(rec) + "\n")
    for k in fs:
        print(k, {c: round(res[k][c]["log2_N_emp"], 3) for c in res[k]}, {c: (round(x, 3) if x is not None else None) for c, x in means[k].items()}, flush=True)

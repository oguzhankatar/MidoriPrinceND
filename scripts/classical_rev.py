"""Classical output-difference statistics, second-phase analyses (GPU): table replications, a regularised table estimator
and combined statistics, all measured with the empirical protocol of scripts/empirical_n.py (mode emp).

Table estimators (counts of 2^log2_est fresh real pairs):
  jeffreys  plug-in tables with +0.5 per entry, as in scripts/classical_baselines.py
  reg, regng, regemp  shrinkage q(v) = (n(v) + a pi(v)) / (n + a) towards a target pi, per 16-bit column and for the activity
            pattern; the target (uniform, or the product of the four smoothed cell marginals of the column; for the
            activity pattern uniform over the 2^16 patterns, the random-class distribution, or the product of the 16 smoothed
            cell activity probabilities) and the
            strength a (2^-40 ... 2^30 in steps of 2^0.5; jeffreys is the uniform target with a = 2^15) are chosen by five-fold
            cross-validation on the same real pairs (reg: held-out log-likelihood; regng: held-out Gaussian data
            complexity of the statistic, see cv_choose; regemp: held-out data complexity of the i.i.d. sum computed
            exactly from the held-out scores, see cv_choose_emp, steps of 2^1), and the tables are then re-estimated from all of them with
            the chosen values. The random class needs no estimate (uniform), so the offline data are the same real
            pairs as for jeffreys.
Statistics per pair (D = C xor C'): cols_nb = sum_c log(2^16 q_c(D_c)), activity = log(P_real(a) / P_rand(a)).
Modes:
  reps  <r> <delta64> <log2_est> <R> <T> <Nmin> <Nmax> [est=jeffreys|reg|regng|regemp]
        R independent table estimates (seed from the arguments and the replicate index), each evaluated with T trials
        per class (one fresh random key per trial); one record per replicate with N_emp of cols_nb and activity.
  combo <r> <delta64> <budget> <T> <Nmin> <Nmax> [est=jeffreys|reg|regng|regemp]
        budget "equal": tables from 4*10^6 real pairs and the combination fitted on 10^6 further real pairs (and
        10^6 random pairs, which are free), 5*10^6 real pairs in all, as many as the networks' training data contain;
        budget "large": tables from 2^32 pairs, fit on 2^22 real pairs. Combined statistics: logistic regression of
        the class on (cols_nb, activity) ("combo2") and on (the four column terms, activity) ("combo5"); the
        statistic is the fitted linear predictor. cols_nb and activity of the same tables are measured as well.
Add cipher=prince for PRINCE (rounds = S-box layers).
-> analysis/classical_rev.jsonl
Usage: python -m scripts.classical_rev <mode> <args...>"""
import sys, json, math, time, zlib, subprocess
import numpy as np, torch
import scripts.empirical_n as EN
import scripts.classical_baselines as CB
from nd.midori_torch import _nibbles

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
ARGS = [a for a in sys.argv[1:] if a != "cipher=prince" and not a.startswith("est=")]
EST = next((a[4:] for a in sys.argv[1:] if a.startswith("est=")), "jeffreys")
CIPHER = EN.CIPHER
W = CB.W
BITS = ((torch.arange(65536, device=dev).unsqueeze(1) >> torch.arange(15, -1, -1, device=dev)) & 1).double()
A0 = -40.0
GRID_A = [2.0 ** (A0 + 0.5 * i) for i in range(141)]       # 2^-40 ... 2^30


def counts(r, dn, n, gen, folds=1, keep=False):
    """Per fold: cell counts (16,16), column counts (4,65536), activity counts (65536) [, the differences D (uint8)]."""
    out = []
    per = [n // folds + (1 if i < n % folds else 0) for i in range(folds)]
    for m_f in per:
        cell = torch.zeros(16, 16, dtype=torch.float64, device=dev)
        col = torch.zeros(4, 65536, dtype=torch.float64, device=dev)
        act = torch.zeros(65536, dtype=torch.float64, device=dev); kept = []
        for m in CB.chunks(m_f):
            D = CB.pairs(m, r, dn, True, gen)
            if keep:
                kept.append(D.to(torch.uint8))
            for j in range(16):
                cell[j] += torch.bincount(D[:, j], minlength=16).double()
            for c in range(4):
                col[c] += torch.bincount(CB.col_index(D, c), minlength=65536).double()
            act += torch.bincount(((D != 0).long() * W).sum(1), minlength=65536).double()
        out.append((cell, col, act, torch.cat(kept)) if keep else (cell, col, act))
    return out


def n_iid(s1, s0, lo=2.0, hi=20.0):
    """log2 of the number N of pairs at which the 1% quantile of the sum of N i.i.d. real-pair scores (distributed as
    the sample s1) exceeds the 99% quantile of the sum of N i.i.d. random-pair scores (sample s0); the distributions of
    the sums are computed exactly from the binned samples by FFT, and the root is interpolated in log2 N."""
    shift = s0.mean(); x1 = (s1 - shift).double(); x0 = (s0 - shift).double()
    if float(x1.mean()) <= 0:
        return float("inf")
    sd = float(torch.sqrt(0.5 * (x1.var() + x0.var())))
    delta = sd / 16; xmin = float(torch.minimum(x1.min(), x0.min()))
    nb = int(float(torch.maximum(x1.max(), x0.max()) - xmin) / delta) + 2
    hist = [torch.bincount(((x - xmin) / delta).long(), minlength=nb).double() for x in (x1, x0)]
    hist = [h / h.sum() for h in hist]
    def quant(h, N, q):
        mean_k = float((h * torch.arange(nb, device=dev, dtype=torch.float64)).sum())
        L = 1 << max(16, int(math.ceil(math.log2(64 * 16 * math.sqrt(N) + 4 * nb))))
        F = torch.fft.rfft(torch.nn.functional.pad(h, (0, L - nb)))
        P = torch.fft.irfft(torch.pow(F, N), n=L).clamp(min=0)
        c = N * mean_k; j = torch.arange(L, device=dev, dtype=torch.float64)
        K = j + L * torch.round((c - j) / L)                                   # unwrap around the expected index
        o = torch.argsort(K); cdf = torch.cumsum(P[o], 0); cdf = cdf / cdf[-1]
        i = int(torch.searchsorted(cdf, torch.tensor([q], device=dev, dtype=torch.float64)))
        return (float(K[o][min(i, L - 1)]) + 0.5 * N) * delta + N * xmin
    g = lambda lN: quant(hist[0], int(round(2 ** lN)), 0.01) - quant(hist[1], int(round(2 ** lN)), 0.99)
    if g(hi) <= 0:
        return float("inf")
    if g(lo) > 0:
        return lo
    a, b = lo, hi; ga, gb = g(a), g(b)
    for _ in range(22):
        m = 0.5 * (a + b); gm = g(m)
        if gm > 0: b, gb = m, gm
        else: a, ga = m, gm
    return a + (b - a) * (-ga) / (gb - ga)


def cv_choose_emp(folds, gen):
    """est=regemp: five-fold cross-validation; for every (target, a) the scores of all held-out real pairs (each fold
    scored with the tables of the other four) and of as many fresh random pairs (free: D is uniform) give the
    data complexity of the i.i.d. sum (n_iid); one (target, a) for all four columns, one for the activity pattern."""
    F = len(folds)
    tot_cell = sum(f[0] for f in folds); tot_col = sum(f[1] for f in folds); tot_act = sum(f[2] for f in folds)
    rand = [torch.randint(0, 16, f[3].shape, device=dev, generator=gen) for f in folds]
    held = [f[3].long() for f in folds]
    ci = lambda D: [CB.col_index(D, c) for c in range(4)]
    act = lambda D: ((D != 0).long() * W).sum(1)
    IH = [ci(D) for D in held]; IR = [ci(D) for D in rand]; AH = [act(D) for D in held]; AR = [act(D) for D in rand]
    TG = [targets(tot_cell - folds[f][0], None) for f in range(F)]
    uni = torch.full((65536,), 1 / 65536, dtype=torch.float64, device=dev)
    grid = [2.0 ** (A0 + i) for i in range(71)]
    res_col, res_act = {}, {}
    for tname in ("uniform", "cellprod"):
        for a in grid:
            s1, s0 = [], []
            for f in range(F):
                col_tr = tot_col - folds[f][1]; prods = TG[f][0]
                L = [torch.log(65536 * (col_tr[c] + a * (prods[c] if tname == "cellprod" else uni)) / (col_tr[c].sum() + a)) for c in range(4)]
                s1.append(sum(L[c][IH[f][c]] for c in range(4))); s0.append(sum(L[c][IR[f][c]] for c in range(4)))
            res_col[(tname, a)] = n_iid(torch.cat(s1), torch.cat(s0))
    for tname in ("uniform", "uniform_random", "cellprod"):
        for a in grid:
            s1, s0 = [], []
            for f in range(F):
                act_tr = tot_act - folds[f][2]; _, act_prod, act_rand = TG[f]
                pi = {"uniform": uni, "uniform_random": act_rand, "cellprod": act_prod}[tname]
                La = torch.log((act_tr + a * pi) / (act_tr.sum() + a) / act_rand)
                s1.append(La[AH[f]]); s0.append(La[AR[f]])
            res_act[(tname, a)] = n_iid(torch.cat(s1), torch.cat(s0))
    def best(d):
        (t, a), v = min(d.items(), key=lambda kv: kv[1])
        return dict(target=t, log2_a=math.log2(a), edge=a in (grid[0], grid[-1]), cv_log2_N=v)
    bc = best(res_col); ba = best(res_act)
    bc["cv_log2_N_jeffreys"] = res_col[("uniform", 2.0 ** 15)]; ba["cv_log2_N_jeffreys"] = res_act[("uniform", 2.0 ** 15)]
    return [dict(bc) for _ in range(4)], ba, tot_cell, tot_col, tot_act


def targets(cell, col_c):
    """Targets for column c (given its four cell count rows) and for the activity pattern."""
    pc = (cell + 0.5) / (cell.sum(1, keepdim=True) + 8.0)                    # smoothed cell marginals (16,16)
    v = torch.arange(65536, device=dev)
    prods = []
    for c in range(4):
        j = [4 * c, 4 * c + 1, 4 * c + 2, 4 * c + 3]
        prods.append(pc[j[0]][(v >> 12) & 15] * pc[j[1]][(v >> 8) & 15] * pc[j[2]][(v >> 4) & 15] * pc[j[3]][v & 15])
    pnz = 1 - pc[:, 0]                                                         # P(cell active)
    act_prod = torch.exp((BITS * torch.log(pnz) + (1 - BITS) * torch.log(1 - pnz)).sum(1))
    act_rand = torch.exp((BITS * math.log(15 / 16) + (1 - BITS) * math.log(1 / 16)).sum(1))
    return prods, act_prod, act_rand


def cv_choose(folds):
    """Five-fold cross-validation over (target, a). est=reg: held-out log-likelihood of the real pairs, chosen per
    column and for the activity pattern. est=regng: held-out Gaussian data complexity N_G of the statistic (mean and
    variance on the held-out real pairs; the random class is uniform, so its moments are exact), one (target, a) for
    all four columns (columns treated as independent when their moments are added) and one for the activity pattern."""
    F = len(folds)
    tot_cell = sum(f[0] for f in folds); tot_col = sum(f[1] for f in folds); tot_act = sum(f[2] for f in folds)
    A = torch.tensor(GRID_A, dtype=torch.float64, device=dev).unsqueeze(1)
    G = len(GRID_A); z = lambda: torch.zeros(G, dtype=torch.float64, device=dev)
    TC = ("uniform", "cellprod"); TA = ("uniform", "uniform_random", "cellprod")
    ll_col = {c: {t: z() for t in TC} for c in range(4)}; ll_act = {t: z() for t in TA}
    mom_col = {t: [z() for _ in range(4)] for t in TC}       # sums over folds and columns: m1, s1^2, m0, s0^2
    mom_act = {t: [z() for _ in range(4)] for t in TA}
    def add_mom(acc, L, held, p0):
        n_h = held.sum()
        m1 = (held.unsqueeze(0) * L).sum(1) / n_h; v1 = (held.unsqueeze(0) * L * L).sum(1) / n_h - m1 ** 2
        m0 = (p0.unsqueeze(0) * L).sum(1); v0 = (p0.unsqueeze(0) * L * L).sum(1) - m0 ** 2     # exact, random class
        for k, x in enumerate((m1, v1, m0, v0)):
            acc[k] += x / F
    for f in range(F):
        cell_tr = tot_cell - folds[f][0]; col_tr = tot_col - folds[f][1]; act_tr = tot_act - folds[f][2]
        prods, act_prod, act_rand = targets(cell_tr, None)
        uni = torch.full((65536,), 1 / 65536, dtype=torch.float64, device=dev)
        for c in range(4):
            n_tr = col_tr[c].sum(); held = folds[f][1][c]
            for name, pi in (("uniform", uni), ("cellprod", prods[c])):
                q = (col_tr[c].unsqueeze(0) + A * pi.unsqueeze(0)) / (n_tr + A)
                ll_col[c][name] += (held.unsqueeze(0) * torch.log(q)).sum(1)
                add_mom(mom_col[name], torch.log(65536 * q), held, uni)
        n_tr = act_tr.sum(); held = folds[f][2]
        for name, pi in (("uniform", uni), ("uniform_random", act_rand), ("cellprod", act_prod)):
            q = (act_tr.unsqueeze(0) + A * pi.unsqueeze(0)) / (n_tr + A)
            ll_act[name] += (held.unsqueeze(0) * torch.log(q)).sum(1)
            add_mom(mom_act[name], torch.log(q / act_rand), held, act_rand)
    def best_max(d):
        name, i = max(((k, int(torch.argmax(v))) for k, v in d.items()), key=lambda t: float(d[t[0]][t[1]]))
        return dict(target=name, log2_a=math.log2(GRID_A[i]), edge=i in (0, len(GRID_A) - 1))
    def ng(m):
        m1, v1, m0, v0 = m; dm = m1 - m0
        out = (2.3263478740408408 * (v0.clamp(min=0).sqrt() + v1.clamp(min=0).sqrt()) / dm) ** 2
        return torch.where(dm > 0, out, torch.full_like(out, float("inf")))
    if EST == "reg":
        ch_col = [best_max(ll_col[c]) for c in range(4)]; ch_act = best_max(ll_act)
    else:
        cand = {t: -torch.log2(ng(mom_col[t])) for t in TC}
        b = best_max(cand); ch_col = [dict(b) for _ in range(4)]
        ch_col[0]["cv_log2_NG"] = -float(cand[b["target"]][int(round((b["log2_a"] - A0) / 0.5))])
        cand = {t: -torch.log2(ng(mom_act[t])) for t in TA}
        ch_act = best_max(cand); ch_act["cv_log2_NG"] = -float(cand[ch_act["target"]][int(round((ch_act["log2_a"] - A0) / 0.5))])
    return ch_col, ch_act, tot_cell, tot_col, tot_act


def tables(r, dn, n, gen):
    """Log tables for cols_nb (per column) and activity under the chosen estimator."""
    if EST == "jeffreys":
        (cell, col, act), = counts(r, dn, n, gen)
        qc = (col + 0.5) / (col.sum(1, keepdim=True) + 32768.0)
        pa = (act + 0.5) / (act.sum() + 32768.0)
        _, _, act_rand = targets(cell, None)
        return dict(lq=torch.log(65536 * qc), la=torch.log(pa / act_rand), choice=None)
    if EST == "regemp":
        ch_col, ch_act, cell, col, act = cv_choose_emp(counts(r, dn, n, gen, folds=5, keep=True), gen)
    else:
        ch_col, ch_act, cell, col, act = cv_choose(counts(r, dn, n, gen, folds=5))
    prods, act_prod, act_rand = targets(cell, None)
    lq = torch.zeros(4, 65536, dtype=torch.float64, device=dev)
    for c in range(4):
        pi = prods[c] if ch_col[c]["target"] == "cellprod" else torch.full((65536,), 1 / 65536, dtype=torch.float64, device=dev)
        a = 2.0 ** ch_col[c]["log2_a"]
        lq[c] = torch.log(65536 * (col[c] + a * pi) / (col[c].sum() + a))
    pi = {"uniform": torch.full((65536,), 1 / 65536, dtype=torch.float64, device=dev), "uniform_random": act_rand,
          "cellprod": act_prod}[ch_act["target"]]; a = 2.0 ** ch_act["log2_a"]
    pa = (act + a * pi) / (act.sum() + a)
    return dict(lq=lq, la=torch.log(pa / act_rand), choice=dict(columns=ch_col, activity=ch_act))


def features(Tb, D):
    cols = torch.stack([Tb["lq"][c][CB.col_index(D, c)] for c in range(4)], 1)
    return cols, Tb["la"][((D != 0).long() * W).sum(1)]


def grid_of(Nmin, Nmax):
    g = sorted({int(round(Nmin * 2 ** (j / 4))) for j in range(int(4 * math.log2(Nmax / Nmin)) + 1)})
    return [x for x in g if x <= Nmax]


def trial_sums_multi(fs, T, grid, real, gen, r):
    """{name: (T, len(grid))} cumulative sums at the grid points; one fresh random key per trial; all statistics on
    the same pairs."""
    Nmax = grid[-1]; out = {k: np.zeros((T, len(grid))) for k in fs}
    gi = torch.tensor(grid, device=dev) - 1
    per = max(1, EN.CH // Nmax)
    for t0 in range(0, T, per):
        nt = min(per, T - t0)
        k0, k1 = EN.ri(nt, gen), EN.ri(nt, gen)
        K0 = k0.repeat_interleave(Nmax, 0); K1 = k1.repeat_interleave(Nmax, 0)
        p0 = EN.ri(nt * Nmax, gen); p1 = p0 ^ EN.DELTA if real else EN.ri(nt * Nmax, gen)
        D = EN.mt.encrypt(p0, K0, K1, r) ^ EN.mt.encrypt(p1, K0, K1, r)
        for k, f in fs.items():
            v = f(D).double().view(nt, Nmax)
            out[k][t0:t0 + nt] = torch.cumsum(v, 1)[:, gi].cpu().numpy()
    return out


def measure(fs, T, Nmin, Nmax, gen, r, seed, nboot=200):
    grid = grid_of(Nmin, Nmax)
    R = trial_sums_multi(fs, T, grid, True, gen, r); Q = trial_sums_multi(fs, T, grid, False, gen, r)
    res = {}
    for k in fs:
        n_hat, g, miss = EN.nemp(R[k], Q[k], grid, False)
        rng = np.random.default_rng(seed + zlib.crc32(k.encode())); boots = []
        for _ in range(nboot):
            i = rng.integers(0, T, T); j = rng.integers(0, T, T)
            boots.append(EN.nemp(R[k][i], Q[k][j], grid, False)[0])
        boots = np.array(boots); boots = boots[np.isfinite(boots)]
        kk = next((i for i, gg in enumerate(grid) if gg >= n_hat), len(grid) - 1); h = T // 2
        t_k = np.quantile(Q[k][:h, kk], 0.99)
        res[k] = dict(log2_N_emp=math.log2(n_hat) if n_hat == n_hat else None,
                      log2_N_emp_ci95=[float(np.log2(np.quantile(boots, 0.025))), float(np.log2(np.quantile(boots, 0.975)))] if len(boots) > 10 else None,
                      check=dict(N=grid[kk], misses=int((R[k][:, kk] <= t_k).sum()), n_real=T,
                                 false_alarms=int((Q[k][h:, kk] > t_k).sum()), n_random=T - h))
    return res, grid


def fit_logistic(X1, X0):
    """Logistic regression real (1) vs random (0) on standardised features; returns the linear predictor as a function."""
    X = torch.cat([X1, X0]); y = torch.cat([torch.ones(len(X1)), torch.zeros(len(X0))]).to(dev).double()
    mu, sd = X.mean(0), X.std(0).clamp_min(1e-12)
    Z = (X - mu) / sd
    w = torch.zeros(X.shape[1], dtype=torch.float64, device=dev, requires_grad=True)
    b = torch.zeros(1, dtype=torch.float64, device=dev, requires_grad=True)
    opt = torch.optim.LBFGS([w, b], max_iter=200, line_search_fn="strong_wolfe")
    def closure():
        opt.zero_grad(); l = torch.nn.functional.binary_cross_entropy_with_logits(Z @ w + b, y); l.backward(); return l
    opt.step(closure)
    w_raw = (w / sd).detach()
    return w_raw, dict(weights_raw=w_raw.tolist(), weights_std=w.detach().tolist())


if __name__ == "__main__":
    mode, r, d64 = ARGS[0], int(ARGS[1]), int(ARGS[2], 16)
    EN.DELTA = torch.tensor(_nibbles(d64), device=dev); dn = EN.DELTA
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "nd", "scripts"], capture_output=True, text=True).stdout.strip())
    base = dict(cipher=CIPHER, rounds=r, delta=hex(d64), mode=mode, estimator=EST, git_commit=commit, git_dirty=dirty)
    if mode == "reps":
        lge, Rn, T, Nmin, Nmax = float(ARGS[3]), int(ARGS[4]), int(ARGS[5]), int(ARGS[6]), int(ARGS[7])
        # resume (added 2026-12-09 after an unexpected system restart): replicates already written with the same seed,
        # T and grid by committed code are skipped; seeds depend only on the arguments and the replicate index
        done = set()
        try:
            for l in open("analysis/classical_rev.jsonl", encoding="utf8"):
                q = json.loads(l)
                if q.get("mode") == "reps" and not q.get("git_dirty") and q.get("T") == T and q.get("grid", [0])[0] >= Nmin:
                    done.add(q["seed"])
        except FileNotFoundError:
            pass
        for i in range(Rn):
            t0 = time.time()
            seed = zlib.crc32(f"rev|reps|{CIPHER}|{r}|{d64:x}|{lge:g}|{EST}|{i}".encode())
            if seed in done:
                print("replicate", i, "already recorded, skipped", flush=True); continue
            gen = torch.Generator(device=dev); gen.manual_seed(seed)
            Tb = tables(r, dn, int(round(2 ** lge)), gen)
            fs = {"cols_nb": lambda D: features(Tb, D)[0].sum(1), "activity": lambda D: features(Tb, D)[1]}
            res, grid = measure(fs, T, Nmin, Nmax, gen, r, seed, nboot=100)
            rec = dict(base, log2_est=lge, replicate=i, seed=seed, T=T, grid=[grid[0], grid[-1]], choice=Tb["choice"],
                       stats=res, seconds=round(time.time() - t0, 1))
            open("analysis/classical_rev.jsonl", "a").write(json.dumps(rec) + "\n")
            print(json.dumps({k: rec[k] for k in ("replicate", "estimator", "log2_est")}),
                  {k: round(v["log2_N_emp"], 3) for k, v in res.items()}, flush=True)
    elif mode == "combo":
        budget, T, Nmin, Nmax = ARGS[3], int(ARGS[4]), int(ARGS[5]), int(ARGS[6])
        n_tab, n_fit = (4_000_000, 1_000_000) if budget == "equal" else (1 << 32, 1 << 22)
        t0 = time.time()
        seed = zlib.crc32(f"rev|combo|{CIPHER}|{r}|{d64:x}|{budget}|{EST}".encode())
        gen = torch.Generator(device=dev); gen.manual_seed(seed)
        Tb = tables(r, dn, n_tab, gen)
        F1 = []; F0 = []
        for real, acc in ((True, F1), (False, F0)):
            for m in CB.chunks(n_fit):
                cols, act = features(Tb, CB.pairs(m, r, dn, real, gen))
                acc.append(torch.cat([cols, act.unsqueeze(1)], 1))
        F1 = torch.cat(F1); F0 = torch.cat(F0)
        two = lambda F: torch.stack([F[:, :4].sum(1), F[:, 4]], 1)
        w2, info2 = fit_logistic(two(F1), two(F0)); w5, info5 = fit_logistic(F1, F0)
        def f_combo2(D):
            cols, act = features(Tb, D); return cols.sum(1) * w2[0] + act * w2[1]
        def f_combo5(D):
            cols, act = features(Tb, D); return (torch.cat([cols, act.unsqueeze(1)], 1) * w5).sum(1)
        fs = {"cols_nb": lambda D: features(Tb, D)[0].sum(1), "activity": lambda D: features(Tb, D)[1],
              "combo2": f_combo2, "combo5": f_combo5}
        res, grid = measure(fs, T, Nmin, Nmax, gen, r, seed)
        rec = dict(base, budget=budget, n_tables=n_tab, n_fit_real=n_fit, seed=seed, T=T, grid=[grid[0], grid[-1]],
                   choice=Tb["choice"], combo2=info2, combo5=info5, stats=res, seconds=round(time.time() - t0, 1))
        open("analysis/classical_rev.jsonl", "a").write(json.dumps(rec) + "\n")
        print(json.dumps({k: v for k, v in rec.items() if k not in ("choice",)}), flush=True)
    else:
        raise SystemExit("mode must be reps or combo")

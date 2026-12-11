"""Empirical data complexity, per-key data complexity and prefix-conformance split, for neural, classical and DL
distinguishers under one protocol (GPU). Midori64 or PRINCE (add cipher=prince; rounds = S-box layers).

Statistic per pair (larger = more cipher-like):
  neural:<run_id>                 logit of the trained network (a positive affine map of the calibrated LLR, so all
                                  quantile-based decisions are identical to those of the calibrated LLR)
  classical:<stat>:<log2_est>[:prefix]  stat in {cols_nb, col_best, activity, cells_nb, cell_best} from
                                  scripts.classical_baselines, tables estimated on 2^log2_est fresh real pairs (prefix:
                                  estimated at 5 rounds with dA, evaluated at 6 rounds)
  dl1 / dl2                       Yan et al. DL statistic T - 1/2 (T = 1[<O, C xor C'> = 0]); dl1: one-sided with the
                                  published sign (sum > t); dl2: two-sided, |sum| > t
Modes:
  emp <T> <Nmin> <Nmax>     T trials per class, each with ONE fresh random key and Nmax fresh pairs; cipher trials use
                            (P, P xor Delta), random trials (P, P') with P' uniform, both encrypted under the trial key.
                            For each N on a grid (4 points per octave) g(N) = q_real(1%) - q_random(99%) of the N-pair
                            sums; g(N)/sqrt(N) is linear in sqrt(N) for sums of i.i.d. terms, so N_emp (alpha = beta = 1%)
                            is the root of a least-squares line through the grid points with 0 < miss rate estimate;
                            95% interval by bootstrap over trials. A direct check at the first grid N >= N_emp: threshold
                            = 99% quantile of half of the random trials, false alarms counted on the other half.
                            For Nmax <= 64 the grid is every integer, and the first N with q_real(1%) > q_random(99%)
                            is reported as well (first_grid_N_separated, with a bootstrap 95% interval); for such
                            small N this integer is the primary value, since the fit assumes a continuous statistic.
  perkey <K> <log2_n>       K fixed random keys, 2^log2_n pairs per class and key; per-key Gaussian N_G.
  conform <log2_n>          (6-round prefix only) mean and SD of the statistic on real pairs that follow / do not follow
                            the one-round transition Delta6 -> dA, and on random pairs; N_G of each real subset.
Usage: python -m scripts.empirical_n <statistic> <rounds> <delta64 hex> <mode> <args...> [cipher=prince]
-> analysis/empirical_n.jsonl"""
import sys, json, math, time, zlib, subprocess
import numpy as np, torch
from scipy.stats import norm
from nd.midori_torch import MidoriTorch, _nibbles
from nd.prince_torch import PrinceTorch

Z = norm.ppf(0.99)
dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CIPHER = "prince" if "cipher=prince" in sys.argv else "midori64"
ARGS = [a for a in sys.argv[1:] if a != "cipher=prince"]
mt = PrinceTorch(dev) if CIPHER == "prince" else MidoriTorch(dev)
CH = 1 << 21
PAR = torch.tensor([bin(v).count("1") & 1 for v in range(16)], device=dev)
DA = torch.tensor(_nibbles(0xa), device=dev)


def make_stat(spec, r, gen):
    kind = spec.split(":")
    if kind[0] == "neural":
        from nd.model import GohrNet
        rec = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}[kind[1]]
        rep = rec["rep"]; nw = {"pair": 4, "pair_diff": 6, "diff": 2}[rep]
        m = GohrNet(num_words=nw, word_bits=32, depth=rec["depth"]).to(dev)
        m.load_state_dict(torch.load(f"results_v2/{kind[1]}.pt", map_location=dev)); m.eval()

        def f(c0, c1):
            parts = {"pair": [c0, c1], "pair_diff": [c0, c1, c0 ^ c1], "diff": [c0 ^ c1]}[rep]
            X = torch.cat([mt.bits(t) for t in parts], 1).float()
            with torch.no_grad():
                return torch.cat([m(X[i:i + (1 << 18)]).float().view(-1) for i in range(0, X.shape[0], 1 << 18)]).double()
        return f, dict(run_id=kind[1], model_rounds=rec["rounds"], rep=rep, train_seed=rec["seed"], tag=rec["tag"])
    if kind[0] == "classical":
        import scripts.classical_baselines as CB
        stat, lge = kind[1], float(kind[2]); pre = len(kind) > 3 and kind[3] == "prefix"
        dn_est = DA if pre else DELTA
        E = CB.estimate(5 if pre else r, dn_est, int(round(2 ** lge)), gen)
        return (lambda c0, c1: CB.stats(E, c0 ^ c1)[stat].double()), dict(stat=stat, log2_est=lge, prefix=pre)
    if kind[0] in ("dl1", "dl2"):
        from scripts.dl_check import YAN, YAN_EXP
        o = torch.tensor(_nibbles(YAN[r][1]), device=dev)
        return (lambda c0, c1: ((PAR[(c0 ^ c1) & o].sum(1) % 2 == 0).double() - 0.5)), dict(dl=kind[0])
    raise ValueError(spec)


def ri(n, gen):
    return torch.randint(0, 16, (n, 16), device=dev, generator=gen)


def pair_stat(f, n, real, k0, k1, gen, r):
    p0 = ri(n, gen); p1 = p0 ^ DELTA if real else ri(n, gen)
    return f(mt.encrypt(p0, k0, k1, r), mt.encrypt(p1, k0, k1, r))


def trial_sums(f, T, Nmax, grid, real, gen, r):
    """(T, len(grid)) cumulative sums at the grid points; one random key per trial."""
    out = torch.zeros(T, len(grid), dtype=torch.float64)
    gi = torch.tensor(grid, device=dev) - 1
    per = max(1, CH // Nmax)
    for t0 in range(0, T, per):
        nt = min(per, T - t0)
        k0, k1 = ri(nt, gen), ri(nt, gen)
        if Nmax <= CH:
            K0 = k0.repeat_interleave(Nmax, 0); K1 = k1.repeat_interleave(Nmax, 0)
            v = pair_stat(f, nt * Nmax, real, K0, K1, gen, r).view(nt, Nmax)
            out[t0:t0 + nt] = torch.cumsum(v, 1)[:, gi].cpu()
        else:                                       # one trial at a time, in chunks
            acc = 0.0; done = 0; row = []
            for g in grid:
                while done < g:
                    m = min(CH, g - done)
                    acc += float(pair_stat(f, m, real, k0.expand(m, 16), k1.expand(m, 16), gen, r).sum()); done += m
                row.append(acc)
            out[t0] = torch.tensor(row, dtype=torch.float64)
    return out.numpy()


def nemp(R, Q, grid, two_sided):
    if two_sided:
        R, Q = np.abs(R), np.abs(Q)
    g = np.quantile(R, 0.01, axis=0) - np.quantile(Q, 0.99, axis=0)
    x = np.sqrt(np.array(grid, float)); y = g / x
    miss_est = (R <= np.quantile(Q, 0.99, axis=0)).mean(0)
    sel = (miss_est > 0) & (miss_est < 0.9)
    if sel.sum() < 2:
        sel = np.ones_like(sel)
    a, b = np.polyfit(x[sel], y[sel], 1)
    return (-b / a) ** 2 if a > 0 and -b / a > 0 else float("nan"), g, miss_est


if __name__ == "__main__":
    spec, r, d64, mode = ARGS[0], int(ARGS[1]), int(ARGS[2], 16), ARGS[3]
    DELTA = torch.tensor(_nibbles(d64), device=dev)
    seed = zlib.crc32(("emp|" + CIPHER + "|" + "|".join(ARGS)).encode())
    gen = torch.Generator(device=dev); gen.manual_seed(seed); t0 = time.time()
    f, meta = make_stat(spec, r, gen)
    rec = dict(cipher=CIPHER, statistic=spec, rounds=r, delta=hex(d64), mode=mode, seed=seed, **meta)
    if mode == "emp":
        T, Nmin, Nmax = int(ARGS[4]), int(ARGS[5]), int(ARGS[6])
        grid = sorted({int(round(Nmin * 2 ** (j / 4))) for j in range(int(4 * math.log2(Nmax / Nmin)) + 1)})
        grid = [g for g in grid if g <= Nmax]
        if Nmax <= 64:                          # small N: every integer
            grid = list(range(Nmin, Nmax + 1))
        Nmax = grid[-1]
        R = trial_sums(f, T, Nmax, grid, True, gen, r)
        Q = trial_sums(f, T, Nmax, grid, False, gen, r)
        two = spec.startswith("dl2")
        n_hat, g, miss_est = nemp(R, Q, grid, two)
        rng = np.random.default_rng(seed); boots = []
        for _ in range(200):
            i = rng.integers(0, T, T); j = rng.integers(0, T, T)
            boots.append(nemp(R[i], Q[j], grid, two)[0])
        boots = np.array(boots); boots = boots[np.isfinite(boots)]
        fs_boot = None
        if Nmax <= 64:                          # bootstrap of the first separated integer N
            RR0, QQ0 = (np.abs(R), np.abs(Q)) if two else (R, Q)
            fsb = []
            for _ in range(200):
                i = rng.integers(0, T, T); j = rng.integers(0, T, T)
                gb = np.quantile(RR0[i], 0.01, axis=0) - np.quantile(QQ0[j], 0.99, axis=0)
                fsb.append(next((gg for gg, x in zip(grid, gb) if x > 0), np.nan))
            fsb = np.array(fsb, float)
            fs_boot = [float(np.nanquantile(fsb, 0.025)), float(np.nanquantile(fsb, 0.975))] if np.isfinite(fsb).any() else None
        # direct check at the first grid point >= n_hat
        k = next((i for i, gg in enumerate(grid) if gg >= n_hat), len(grid) - 1)
        RR, QQ = (np.abs(R), np.abs(Q)) if two else (R, Q)
        h = T // 2; t_k = np.quantile(QQ[:h, k], 0.99)
        miss = int((RR[:, k] <= t_k).sum()); fa = int((QQ[h:, k] > t_k).sum())
        first_pos = next((gg for gg, x in zip(grid, g) if x > 0), None)   # first grid N with q_real(1%) > q_random(99%)
        rec.update(T=T, grid=grid, g=g.tolist(), miss_est=miss_est.tolist(), first_grid_N_separated=first_pos,
                   first_sep_ci95=fs_boot,
                   N_emp=n_hat, log2_N_emp=math.log2(n_hat) if n_hat == n_hat else None,
                   log2_N_emp_ci95=[float(np.log2(np.quantile(boots, 0.025))), float(np.log2(np.quantile(boots, 0.975)))] if len(boots) > 10 else None,
                   n_boot_finite=int(len(boots)),
                   check=dict(N=grid[k], misses=miss, n_real=T, false_alarms=fa, n_random=T - h))
    elif mode == "perkey":
        K, lg = int(ARGS[4]), float(ARGS[5]); n = int(round(2 ** lg)); res = []
        for _ in range(K):
            k0, k1 = ri(1, gen), ri(1, gen); mom = {}
            for real in (True, False):
                s1 = s2 = 0.0; done = 0
                while done < n:
                    m = min(CH, n - done)
                    v = pair_stat(f, m, real, k0.expand(m, 16), k1.expand(m, 16), gen, r)
                    s1 += float(v.sum()); s2 += float((v * v).sum()); done += m
                mu = s1 / n; mom[real] = (mu, math.sqrt(max(s2 / n - mu * mu, 0)))
            (m1, sd1), (m0, sd0) = mom[True], mom[False]; dm = m1 - m0
            se = math.sqrt((sd0 ** 2 + sd1 ** 2) / n)
            res.append(dict(k0="".join("%x" % x for x in k0[0].tolist()), k1="".join("%x" % x for x in k1[0].tolist()),
                            m1=m1, s1=sd1, m0=m0, s0=sd0, z=dm / se,
                            log2_NG=math.log2(((Z * sd0 + Z * sd1) / dm) ** 2) if dm > 0 else None))
        l = np.array([x["log2_NG"] if x["log2_NG"] is not None else np.inf for x in res])
        rec.update(K=K, n_per_class=n, keys=res, log2_NG_quantiles=np.quantile(l, [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]).tolist(),
                   n_not_distinguished=int(sum(1 for x in res if x["z"] < 3)))
    elif mode == "conform":
        assert CIPHER == "midori64" and r == 6
        lg = float(ARGS[4]); n = int(round(2 ** lg)); acc = {k: [0.0, 0.0, 0] for k in ("conf", "nonconf", "random")}
        done = 0
        while done < n:
            m = min(CH, n - done); k0, k1 = ri(m, gen), ri(m, gen)
            p0 = ri(m, gen); p1 = p0 ^ DELTA
            wk = k0 ^ k1
            def one_round(p):
                s = mt.sb[p ^ wk][:, mt.shuf]; v = s.view(-1, 4, 4)
                return (v ^ v[:, :, 0:1] ^ v[:, :, 1:2] ^ v[:, :, 2:3] ^ v[:, :, 3:4]).reshape(-1, 16) ^ k0 ^ mt.alpha[0]
            conf = ((one_round(p0) ^ one_round(p1)) == DA).all(1)
            v = f(mt.encrypt(p0, k0, k1, 6), mt.encrypt(p1, k0, k1, 6))
            for key, sel in (("conf", conf), ("nonconf", ~conf)):
                a = acc[key]; a[0] += float(v[sel].sum()); a[1] += float((v[sel] ** 2).sum()); a[2] += int(sel.sum())
            v0 = pair_stat(f, m, False, k0, k1, gen, 6)
            a = acc["random"]; a[0] += float(v0.sum()); a[1] += float((v0 ** 2).sum()); a[2] += m
            done += m
        mom = {k: (a[0] / a[2], math.sqrt(max(a[1] / a[2] - (a[0] / a[2]) ** 2, 0)), a[2]) for k, a in acc.items()}
        m0, s0, n0 = mom["random"]; out = {}
        for k in ("conf", "nonconf"):
            mu, sd, nk = mom[k]; se = math.sqrt(sd ** 2 / nk + s0 ** 2 / n0)
            out[k] = dict(mean=mu, sd=sd, n=nk, z_vs_random=(mu - m0) / se)
        out["random"] = dict(mean=m0, sd=s0, n=n0); out["frac_conforming"] = mom["conf"][2] / n
        rec.update(n_pairs=n, conform=out)
    rec["git_commit"] = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    rec["seconds"] = round(time.time() - t0, 1)
    open("analysis/empirical_n.jsonl", "a").write(json.dumps(rec) + "\n")
    print(json.dumps({k: v for k, v in rec.items() if k not in ("keys", "g", "miss_est", "grid")}))

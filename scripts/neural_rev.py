"""Network scores, second-phase analyses (GPU): score calibration and checkpoint selection, measured with the empirical
protocol of scripts/empirical_n.py (mode emp; one fresh random key per trial).

Modes:
  calib <statistic> <r> <delta64> <T> <Nmin> <Nmax> [cipher=prince]
        statistic as in scripts/empirical_n.py (neural:<run_id> or classical:<stat>:<log2_est>). The per-pair score s
        is mapped to an estimated log-likelihood ratio from 2^19 fresh pairs per class (about as many as the
        validation set of a network; fresh key per pair): "cubic" = logistic regression of the class on (s, s^2, s^3),
        "hist20" = log ratio of the class frequencies in 20 quantile bins of s (+0.5 per bin). The raw score, cubic and
        hist20 are evaluated on the same trials. (Platt scaling is affine in s and gives the same decisions as s.)
  ckpt <run_id> <T> <Nmin> <Nmax>
        for a run trained with --save-epochs: for every epoch, the validation accuracy, AUC and loss (validation set
        of the run, regenerated from its seed) and the Gaussian data complexity N_G on the validation set; N_G on
        2^20 fresh pairs per class (test). Selection rules: highest validation accuracy (the rule of the study),
        highest validation AUC, lowest validation loss, lowest validation N_G; N_emp of every selected epoch.
-> analysis/neural_rev.jsonl
Usage: python -m scripts.neural_rev <mode> <args...>"""
import sys, json, math, time, zlib, subprocess, glob, re
import numpy as np, torch
import scripts.empirical_n as EN
from nd.midori_torch import _nibbles

dev = EN.dev
A = EN.ARGS


def scores(f, n, real, gen, r, fixed_key=False):
    out = []; done = 0
    while done < n:
        m = min(EN.CH, n - done)
        k0, k1 = EN.ri(m, gen), EN.ri(m, gen)
        out.append(EN.pair_stat(f, m, real, k0, k1, gen, r)); done += m
    return torch.cat(out)


def calibrators(s1, s0):
    x = torch.cat([s1, s0]); y = torch.cat([torch.ones(len(s1)), torch.zeros(len(s0))]).to(dev).double()
    mu, sd = x.mean(), x.std(); u = (x - mu) / sd
    X = torch.stack([u, u ** 2, u ** 3], 1)
    w = torch.zeros(3, dtype=torch.float64, device=dev, requires_grad=True); b = torch.zeros(1, dtype=torch.float64, device=dev, requires_grad=True)
    opt = torch.optim.LBFGS([w, b], max_iter=200, line_search_fn="strong_wolfe")
    def closure():
        opt.zero_grad(); l = torch.nn.functional.binary_cross_entropy_with_logits(X @ w + b, y); l.backward(); return l
    opt.step(closure); w = w.detach()
    cubic = lambda s: torch.stack([(s - mu) / sd, ((s - mu) / sd) ** 2, ((s - mu) / sd) ** 3], 1) @ w
    edges = torch.quantile(x[torch.randperm(len(x), device=dev)[:1 << 20]].float(), torch.linspace(0, 1, 21, device=dev)[1:-1]).double()
    c1 = torch.bincount(torch.bucketize(s1, edges), minlength=20).double(); c0 = torch.bincount(torch.bucketize(s0, edges), minlength=20).double()
    llr = torch.log((c1 + 0.5) / (c1.sum() + 10)) - torch.log((c0 + 0.5) / (c0.sum() + 10))
    hist = lambda s: llr[torch.bucketize(s, edges)]
    return cubic, hist, dict(cubic_w=w.tolist(), hist_llr=llr.tolist())


def trial_sums_multi(fs, base, T, grid, real, gen, r):
    """base(c0, c1) -> per-pair score; fs: {name: map of the score}; one fresh random key per trial."""
    Nmax = grid[-1]; out = {k: np.zeros((T, len(grid))) for k in fs}
    gi = torch.tensor(grid, device=dev) - 1
    per = max(1, EN.CH // Nmax)
    for t0 in range(0, T, per):
        nt = min(per, T - t0)
        k0, k1 = EN.ri(nt, gen), EN.ri(nt, gen)
        s = EN.pair_stat(base, nt * Nmax, real, k0.repeat_interleave(Nmax, 0), k1.repeat_interleave(Nmax, 0), gen, r)
        for k, g in fs.items():
            out[k][t0:t0 + nt] = torch.cumsum(g(s).double().view(nt, Nmax), 1)[:, gi].cpu().numpy()
    return out


def measure(fs, base, T, Nmin, Nmax, gen, r, seed):
    grid = sorted({int(round(Nmin * 2 ** (j / 4))) for j in range(int(4 * math.log2(Nmax / Nmin)) + 1)})
    grid = [g for g in grid if g <= Nmax]
    R = trial_sums_multi(fs, base, T, grid, True, gen, r); Q = trial_sums_multi(fs, base, T, grid, False, gen, r)
    res = {}
    for k in fs:
        n_hat, g, _ = EN.nemp(R[k], Q[k], grid, False)
        rng = np.random.default_rng(seed + zlib.crc32(k.encode())); boots = []
        for _ in range(200):
            i = rng.integers(0, T, T); j = rng.integers(0, T, T); boots.append(EN.nemp(R[k][i], Q[k][j], grid, False)[0])
        boots = np.array(boots); boots = boots[np.isfinite(boots)]
        # paired bootstrap of the difference to the raw score
        res[k] = dict(log2_N_emp=math.log2(n_hat) if n_hat == n_hat else None,
                      log2_N_emp_ci95=[float(np.log2(np.quantile(boots, 0.025))), float(np.log2(np.quantile(boots, 0.975)))] if len(boots) > 10 else None)
    if "raw" in fs:
        rng = np.random.default_rng(seed + 1)
        for k in fs:
            if k == "raw":
                continue
            d = []
            for _ in range(200):
                i = rng.integers(0, T, T); j = rng.integers(0, T, T)
                a = EN.nemp(R[k][i], Q[k][j], grid, False)[0]; b = EN.nemp(R["raw"][i], Q["raw"][j], grid, False)[0]
                if a > 0 and b > 0 and np.isfinite(a) and np.isfinite(b):
                    d.append(math.log2(a) - math.log2(b))
            res[k]["minus_raw_ci95"] = [float(np.quantile(d, 0.025)), float(np.quantile(d, 0.975))] if len(d) > 10 else None
    return res, grid


def gauss_log2(z1, z0):
    dm = float(z1.mean() - z0.mean())
    return math.log2(((EN.Z * float(z1.std()) + EN.Z * float(z0.std())) / dm) ** 2) if dm > 0 else None


def prov():
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "nd", "scripts"], capture_output=True, text=True).stdout.strip())
    return dict(git_commit=commit, git_dirty=dirty)


if __name__ == "__main__":
    mode = A[0]; t0 = time.time()
    if mode == "calib":
        spec, r, d64, T, Nmin, Nmax = A[1], int(A[2]), int(A[3], 16), int(A[4]), int(A[5]), int(A[6])
        EN.DELTA = torch.tensor(_nibbles(d64), device=dev)
        seed = zlib.crc32(("neural_rev|calib|" + EN.CIPHER + "|" + "|".join(A[1:])).encode())
        gen = torch.Generator(device=dev); gen.manual_seed(seed)
        f, meta = EN.make_stat(spec, r, gen)
        s1 = scores(f, 1 << 19, True, gen, r); s0 = scores(f, 1 << 19, False, gen, r)
        cubic, hist, info = calibrators(s1, s0)
        res, grid = measure({"raw": lambda s: s, "cubic": cubic, "hist20": hist}, f, T, Nmin, Nmax, gen, r, seed)
        rec = dict(mode="calib", cipher=EN.CIPHER, statistic=spec, rounds=r, delta=hex(d64), seed=seed, T=T,
                   grid=[grid[0], grid[-1]], n_cal_per_class=1 << 19, **meta, calibration=info, stats=res, **prov(),
                   seconds=round(time.time() - t0, 1))
    elif mode == "ckpt":
        from nd.model import GohrNet
        from nd.ciphers import CIPHERS
        from nd.data import make_dataset
        rid, T, Nmin, Nmax = A[1], int(A[2]), int(A[3]), int(A[4])
        rr = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}[rid]
        r = rr["rounds"]; delta = tuple(int(d, 16) for d in rr["delta"].split(","))
        EN.DELTA = torch.tensor(_nibbles((delta[0] << 32) | delta[1]), device=dev)
        seed = zlib.crc32(("neural_rev|ckpt|" + EN.CIPHER + "|" + "|".join(A[1:])).encode())
        gen = torch.Generator(device=dev); gen.manual_seed(seed)
        c = CIPHERS[rr["cipher"]]
        Xva, yva = make_dataset(c, rr["n_val"], r, delta, seed=rr["seed"] * 3 + 1, rep=rr["rep"])
        Xva_t = torch.from_numpy(Xva).to(dev); yva_t = torch.from_numpy(yva).to(dev)
        nw = {"pair": 4, "pair_diff": 6, "diff": 2}[rr["rep"]]
        m = GohrNet(num_words=nw, word_bits=32, depth=rr["depth"]).to(dev); m.eval()
        files = sorted(glob.glob(f"results_v2/epochs/{rid}_ep*.pt"), key=lambda p: int(re.search(r"_ep(\d+)\.pt$", p).group(1)))
        def f(c0, c1):
            parts = {"pair": [c0, c1], "pair_diff": [c0, c1, c0 ^ c1], "diff": [c0 ^ c1]}[rr["rep"]]
            X = torch.cat([EN.mt.bits(t) for t in parts], 1).float()
            with torch.no_grad():
                return torch.cat([m(X[i:i + (1 << 18)]).float().view(-1) for i in range(0, X.shape[0], 1 << 18)]).double()
        ep = []
        for p in files:
            m.load_state_dict(torch.load(p, map_location=dev))
            with torch.no_grad():
                z = torch.cat([m(Xva_t[i:i + (1 << 18)].float()).float().view(-1) for i in range(0, len(Xva_t), 1 << 18)]).double()
            y = yva_t.double(); acc = float(((z > 0).double() == y).double().mean())
            order = torch.argsort(z); rk = torch.empty_like(z); rk[order] = torch.arange(1, len(z) + 1, device=dev, dtype=torch.float64)
            n1 = float(y.sum()); n0 = len(y) - n1; auc = float((rk[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
            loss = float(torch.nn.functional.binary_cross_entropy_with_logits(z, y))
            t1 = scores(f, 1 << 20, True, gen, r); t0_ = scores(f, 1 << 20, False, gen, r)
            ep.append(dict(epoch=int(re.search(r"_ep(\d+)\.pt$", p).group(1)), val_acc=acc, val_auc=auc, val_loss=loss,
                           val_log2_NG=gauss_log2(z[y == 1], z[y == 0]), test_log2_NG=gauss_log2(t1, t0_)))
            print(ep[-1], flush=True)
        big = lambda v: -1e9 if v is None else v
        rules = {"val_acc": max(ep, key=lambda e: e["val_acc"])["epoch"], "val_auc": max(ep, key=lambda e: e["val_auc"])["epoch"],
                 "val_loss": min(ep, key=lambda e: e["val_loss"])["epoch"],
                 "val_NG": min(ep, key=lambda e: e["val_log2_NG"] if e["val_log2_NG"] is not None else 1e9)["epoch"]}
        emp = {}
        for e in sorted(set(rules.values())):
            m.load_state_dict(torch.load(f"results_v2/epochs/{rid}_ep{e}.pt", map_location=dev))
            res, grid = measure({"raw": lambda s: s}, f, T, Nmin, Nmax, gen, r, seed + e)
            emp[str(e)] = res["raw"]; print(e, res["raw"], flush=True)
        rec = dict(mode="ckpt", run_id=rid, cipher=rr["cipher"], rounds=r, delta=rr["delta"], rep=rr["rep"], seed=seed, T=T,
                   epochs=ep, rules=rules, emp=emp, **prov(), seconds=round(time.time() - t0, 1))
    else:
        raise SystemExit("mode must be calib or ckpt")
    open("analysis/neural_rev.jsonl", "a").write(json.dumps(rec) + "\n")
    print(json.dumps({k: v for k, v in rec.items() if k not in ("epochs", "calibration")}))

"""Pre-specified evaluation on fresh data (GPU), following analysis/confirm_protocol.md (fixed before the run).

Usage: python -m scripts.confirm_eval <S1|S2|S3> [cipher=prince for S3] [quick] -> analysis/confirm_eval.jsonl
quick: smoke test with small sizes, written to the scratch file given by out=<file> (never to the analysis record).
"""
import csv, sys, json, math, time, zlib, hashlib, subprocess
import numpy as np, torch
from scipy.stats import beta
import scripts.empirical_n as EN
import scripts.classical_baselines as CB
import scripts.classical_rev as CR
from nd.midori_torch import _nibbles

dev = EN.dev
SET = {"S1": ("midori64", 5, 0xa, "combo5_reg_A", (512, 8192)),
       "S2": ("midori64", 5, 0xa00000a00a000, "combo5_reg_A", (256, 4096)),
       "S3": ("prince", 4, 0x100000000, "col4_reg_A", (64, 1024))}
QUICK = "quick" in sys.argv
TA, TB, TC, NBOOT = (200, 400, 400, 50) if QUICK else (4000, 10000, 10000, 1000)
VETO = 1e4


def last_records():
    """Latest emp record per (cipher, rounds, statistic, input difference) of analysis/empirical_n.jsonl."""
    last = {}
    for l in open("analysis/empirical_n.jsonl"):
        r = json.loads(l)
        if r["mode"] != "emp":
            continue
        last[(r.get("cipher", "midori64"), r["rounds"], r["statistic"], r.get("delta"))] = r
    return last


def networks(cipher, r, d64):
    ok = {x["run_id"] for x in csv.DictReader(open("analysis/run_ledger.csv")) if x["success_test"] == "1"}
    runs = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}
    d = hex(d64)
    return [st[7:] for (c, rr, st, dd) in last_records() if c == cipher and rr == r and dd == d
            and st.startswith("neural:") and st[7:] in ok and runs[st[7:]]["tag"] in {"main", "symmetric", "yan_delta", "yan_delta_confirm"}]


def tables(setting, name, est, n, r):
    CR.EST = est
    seed = zlib.crc32(f"confirm|tables|{setting}|{name}".encode())
    gen = torch.Generator(device=dev); gen.manual_seed(seed)
    if QUICK:
        n = min(n, 1 << 20)
    return CR.tables(r, EN.DELTA, n, gen), gen, seed


def classical(setting, r):
    fs, meta = {}, {}
    for name, est, n in (("col4_smooth_A", "jeffreys", 5_000_000), ("col4_reg_A", "regemp", 5_000_000),
                         ("col4_reg_B", "regemp", 5_500_000)):
        Tb, _, seed = tables(setting, name, est, n, r)
        fs[name] = (lambda Tb: lambda D: CR.features(Tb, D)[0].sum(1))(Tb)
        meta[name] = dict(estimator=est, n_tables=n, seed=seed, choice=Tb["choice"])
    for name, est, n in (("combo5_smooth_A", "jeffreys", 4_000_000), ("combo5_reg_A", "regemp", 4_000_000),
                         ("combo5_reg_B", "regemp", 4_500_000)):
        Tb, gen, seed = tables(setting, name, est, n, r)
        nf = 1_000_000 if not QUICK else 1 << 18
        F = {real: torch.cat([torch.cat([c, a.unsqueeze(1)], 1)
                              for c, a in (CR.features(Tb, CB.pairs(m, r, EN.DELTA, real, gen)) for m in CB.chunks(nf))])
             for real in (True, False)}
        w5, info = CR.fit_logistic(F[True], F[False])
        fs[name] = (lambda Tb, w5: lambda D: (torch.cat([CR.features(Tb, D)[0], CR.features(Tb, D)[1].unsqueeze(1)], 1) * w5).sum(1))(Tb, w5)
        meta[name] = dict(estimator=est, n_tables=n, n_fit_real=nf, seed=seed, choice=Tb["choice"], weights_raw=info["weights_raw"])
    return fs, meta


def impossible():
    z = [q for q in map(json.loads, open("analysis/zero_cols.jsonl", encoding="utf-8"))
         if q["cipher"] == "midori64" and q["delta"] == "0xa" and q["rounds"] == 5 and q.get("zeros_equal_impossible")][-1]
    imp = torch.zeros(4, 65536, dtype=torch.bool, device=dev)
    for c in range(4):
        for h in z["zero_values"][str(c)]:
            imp[c, int(h, 16)] = True
    return imp


def sums(stats, T, N, idx, real, gen, r, imp):
    """{name: (T, len(idx))} cumulative sums at the pair counts idx (1-based) of N pairs per trial; one fresh key per
    trial; every statistic on the same pairs."""
    out = {k: np.zeros((T, len(idx))) for k in stats}
    gi = torch.tensor(idx, device=dev) - 1
    per = max(1, EN.CH // N)
    for t0 in range(0, T, per):
        nt = min(per, T - t0)
        k0, k1 = EN.ri(nt, gen), EN.ri(nt, gen)
        K0 = k0.repeat_interleave(N, 0); K1 = k1.repeat_interleave(N, 0)
        p0 = EN.ri(nt * N, gen); p1 = p0 ^ EN.DELTA if real else EN.ri(nt * N, gen)
        c0, c1 = EN.mt.encrypt(p0, K0, K1, r), EN.mt.encrypt(p1, K0, K1, r); D = c0 ^ c1
        h = torch.stack([imp[c][CB.col_index(D, c)] for c in range(4)], 1).any(1).double() if imp is not None else None
        cache = {}
        for k, (kind, f, base, veto) in stats.items():
            if base not in cache:
                cache[base] = (f(c0, c1) if kind == "pair" else f(D)).double()
            v = cache[base] - VETO * h if veto else cache[base]
            out[k][t0:t0 + nt] = torch.cumsum(v.view(nt, N), 1)[:, gi].cpu().numpy()
    return out


def cp(k, n):
    return [float(beta.ppf(0.025, k, n - k + 1)) if k else 0.0, float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0]


if __name__ == "__main__":
    setting = sys.argv[1]
    cipher, r, d64, primary, (Nmin, Nmax) = SET[setting]
    assert cipher == EN.CIPHER, "add cipher=prince for S3"
    t_start = time.time()
    EN.DELTA = torch.tensor(_nibbles(d64), device=dev)
    proto = hashlib.sha256(open("analysis/confirm_protocol.md", "rb").read()).hexdigest()
    imp = impossible() if setting == "S1" else None
    stats, meta = {}, {}
    nets = networks(cipher, r, d64)
    for rid in nets:
        f, m = EN.make_stat("neural:" + rid, r, None)
        stats["neural:" + rid] = ("pair", f, "neural:" + rid, False); meta["neural:" + rid] = m
    cf, cm = classical(setting, r)
    for k, f in cf.items():
        stats[k] = ("diff", f, k, False)
    meta.update(cm)
    if imp is not None:                                   # structure-aware variants (secondary)
        for k in ["col4_smooth_A", "combo5_reg_A"] + ["neural:" + x for x in nets]:
            kind, f, base, _ = stats[k]
            stats[k + "+veto"] = (kind, f, base, True)
    names = list(stats)
    print(setting, len(nets), "networks,", len(names), "statistics", flush=True)
    # set A: N_emp on the grid, paired bootstrap
    grid = CR.grid_of(Nmin, Nmax)
    gA = torch.Generator(device=dev); gA.manual_seed(zlib.crc32(f"confirm|{setting}|A".encode()))
    RA = sums(stats, TA, grid[-1], grid, True, gA, r, imp); QA = sums(stats, TA, grid[-1], grid, False, gA, r, imp)
    nhat = {k: EN.nemp(RA[k], QA[k], grid, False)[0] for k in names}
    rng = np.random.default_rng(zlib.crc32(f"confirm|{setting}|boot".encode()))
    boot = {k: [] for k in names}
    for _ in range(NBOOT):
        i = rng.integers(0, TA, TA); j = rng.integers(0, TA, TA)
        for k in names:
            boot[k].append(EN.nemp(RA[k][i], QA[k][j], grid, False)[0])
    L = {k: np.log2(np.array(v, float)) for k, v in boot.items()}
    l2 = {k: (math.log2(v) if v == v and v > 0 else None) for k, v in nhat.items()}

    def delta(nk, ck):
        """Median over networks of log2 N(net) - log2 N(classical ck); point, 95% interval, share of resamples < 0."""
        pt = float(np.median([l2[n] - l2[ck] for n in nk]))
        b = np.median(np.stack([L[n] - L[ck] for n in nk]), 0); b = b[np.isfinite(b)]
        return dict(median_delta=pt, ci95=[float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))],
                    frac_below_0=float((b < 0).mean()), n_boot_finite=int(len(b)))
    netk = ["neural:" + x for x in nets]
    classical_names = [k for k in names if not k.startswith("neural:") and not k.endswith("+veto")]
    endpoints = {"primary": dict(classical=primary, **delta(netk, primary))}
    for ck in classical_names:
        if ck != primary:
            endpoints["vs_" + ck] = delta(netk, ck)
    per_net = {n: dict(delta=l2[n] - l2[primary], ci95=[float(np.nanquantile(L[n] - L[primary], 0.025)),
                                                        float(np.nanquantile(L[n] - L[primary], 0.975))]) for n in netk}
    if imp is not None:
        vn = [n + "+veto" for n in netk]
        endpoints["veto_networks_vs_veto_primary"] = delta(vn, primary + "+veto")
        endpoints["veto_networks_vs_primary"] = delta(vn, primary)
    # sets B and C: thresholds and final error rates at N_sel = round(N_emp)
    nsel = {k: int(round(v)) for k, v in nhat.items() if v == v and v > 0}
    Nbig = max(nsel.values()); idx = sorted(set(nsel.values()))
    gB = torch.Generator(device=dev); gB.manual_seed(zlib.crc32(f"confirm|{setting}|B".encode()))
    QB = sums(stats, TB, Nbig, idx, False, gB, r, imp)
    gC = torch.Generator(device=dev); gC.manual_seed(zlib.crc32(f"confirm|{setting}|C".encode()))
    RC = sums(stats, TC, Nbig, idx, True, gC, r, imp); QC = sums(stats, TC, Nbig, idx, False, gC, r, imp)
    final = {}
    for k, n in nsel.items():
        c = idx.index(n); t = float(np.quantile(QB[k][:, c], 0.99))
        mi = int((RC[k][:, c] <= t).sum()); fa = int((QC[k][:, c] > t).sum())
        final[k] = dict(N_sel=n, threshold=t, misses=mi, n_real=TC, miss_ci95=cp(mi, TC), false_alarms=fa, n_random=TC,
                        fa_ci95=cp(fa, TC))
    per_stat = {k: dict(log2_N_emp=l2[k], ci95=[float(np.nanquantile(L[k], 0.025)), float(np.nanquantile(L[k], 0.975))],
                        final=final.get(k)) for k in names}
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "nd", "scripts", "analysis/confirm_protocol.md"],
                                capture_output=True, text=True).stdout.strip())
    rec = dict(setting=setting, cipher=cipher, rounds=r, delta=hex(d64), primary=primary, sizes=dict(A=TA, B=TB, C=TC, boot=NBOOT),
               grid=[grid[0], grid[-1]], networks=nets, endpoints=endpoints, per_network=per_net, stats=per_stat, meta=meta,
               protocol_sha256=proto, quick=QUICK, git_commit=commit, git_dirty=dirty, seconds=round(time.time() - t_start, 1))
    out = next((a[4:] for a in sys.argv[1:] if a.startswith("out=")), None if QUICK else "analysis/confirm_eval.jsonl")
    assert out, "quick runs need out=<scratch file>"
    open(out, "a").write(json.dumps(rec) + "\n")
    print(json.dumps(endpoints, indent=1), flush=True)
    for k in names:
        print(k, per_stat[k]["log2_N_emp"], final.get(k, {}).get("misses"), final.get(k, {}).get("false_alarms"), flush=True)

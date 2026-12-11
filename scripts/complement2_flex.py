"""Does the network add information beyond a flexible function of the col4 statistic? (GPU)

complement2.py tests the network term in a logistic regression that is linear in the col4 statistic s. A significant
network term there can mean either that the network carries information not in s, or only that s, as a linear term, is
miscalibrated (e.g. clipped values for impossible differences). This script separates the two on fresh pairs generated
exactly as in complement2.py (one random key per pair, Delta_A, tables from 2^log2_est real pairs), split into a
training and a held-out half:
  cal_s(B)   per-pair log-odds estimated per quantile bin of s (B bins, training half; Laplace smoothing 0.5),
  cal_sz     per-pair log-odds per cell of a Bs x Bz grid of (s-bin, z-bin) quantile bins.
For each, on the held-out half: the mean log-likelihood (nats per pair) and log2 N_G of the calibrated per-pair log-odds
used as the test statistic. The gain of cal_sz over cal_s(Bs*Bz) and over cal_s(Bs) is the information of the network
beyond s that the binning can resolve; a bootstrap 95% interval (200 resamples of the held-out pairs) is given for the
log-likelihood gain and for the N_G difference.
Additive models (version 2; fitted by maximum likelihood on the training half, L2 penalty 1e-7): log-odds
  add_s      = a[s-bin]                 (Bs*Bz quantile bins of s),
  add_sz     = a[s-bin] + b[z-bin]      (plus Bz quantile bins of the network logit),
  add_szlin  = a[s-bin] + c * z         (plus a linear term in the standardised logit).
  add_sl     = a[s-bin] + c_s * s       (version 3: a linear term in the standardised s recovers the variation of s
                                         within its bins),
  add_slz    = a[s-bin] + c_s * s + c_z * z.
The gain of add_slz over add_sl is the information of the network beyond s at one additional parameter.
Their held-out gains over add_s measure the information of the network beyond a fine calibration of s at almost no
estimation cost (Bz - 1 or 1 additional parameters).
Usage: python -m scripts.complement2_flex <run_id> <rounds> <log2_n> <log2_est> <Bs> <Bz> [delta_hex, default a = Delta_A]
       -> analysis/complement2_flex.jsonl"""
import sys, json, math, time, zlib, subprocess
import numpy as np, torch
from nd.midori_torch import MidoriTorch, _nibbles
from nd.model import GohrNet
import scripts.classical_baselines as CB
from scripts.complement2 import lng

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); mt = MidoriTorch(dev)


def edges(x, B):
    return np.unique(np.quantile(x, np.linspace(0, 1, B + 1)[1:-1]))


def cal(idx_tr, y_tr, idx_ho, K):
    """Per-cell log-odds from the training half (Laplace 0.5), applied to the held-out cells."""
    n1 = np.bincount(idx_tr[y_tr == 1], minlength=K) + 0.5
    n0 = np.bincount(idx_tr[y_tr == 0], minlength=K) + 0.5
    lo = np.log(n1 / n0)
    return lo[idx_ho], K


def fit_add(idx, K, y, zlin=None, l2=1e-7):
    """Additive logit sum_k p_k[idx_k] (+ c*zlin) + intercept, maximum likelihood with a small L2 penalty (GPU, LBFGS).
    zlin: None, a vector, or a matrix with one column per linear term.
    Returns a function mapping held-out (idx, zlin) to log-odds."""
    yt = torch.tensor(y, device=dev, dtype=torch.float64)
    it = [torch.tensor(i, device=dev) for i in idx]
    ps = [torch.zeros(k, dtype=torch.float64, device=dev, requires_grad=True) for k in K]
    zl = None if zlin is None else np.asarray(zlin, dtype=np.float64).reshape(len(y), -1)
    c = torch.zeros(1 + (0 if zl is None else zl.shape[1]), dtype=torch.float64, device=dev, requires_grad=True)
    zt_ = torch.tensor(zl, device=dev, dtype=torch.float64) if zl is not None else None
    opt = torch.optim.LBFGS(ps + [c], max_iter=500, tolerance_grad=1e-10, tolerance_change=1e-14, line_search_fn="strong_wolfe")
    def lo_of(ii, zz):
        lo = c[0] + sum(p[i] for p, i in zip(ps, ii))
        return lo + zz @ c[1:] if zz is not None else lo
    def closure():
        opt.zero_grad()
        loss = torch.nn.functional.binary_cross_entropy_with_logits(lo_of(it, zt_), yt) + l2 * sum((p * p).sum() for p in ps)
        loss.backward(); return loss
    opt.step(closure)
    def pred(idx_ho, z_ho=None):
        with torch.no_grad():
            zh = None if z_ho is None else torch.tensor(np.asarray(z_ho, dtype=np.float64).reshape(len(idx_ho[0]), -1), device=dev)
            return lo_of([torch.tensor(i, device=dev) for i in idx_ho], zh).cpu().numpy()
    return pred


def mll(lo, y):
    return float(np.mean(y * lo - np.logaddexp(0, lo)))


if __name__ == "__main__":
    rid, r, lgn, lge, Bs, Bz = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    rec = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}[rid]
    assert rec["rep"] == "pair"
    seed = zlib.crc32(f"complement2_flex|{rid}|{r}|{lgn}|{lge}".encode())
    dhex = sys.argv[7] if len(sys.argv) > 7 else "a"
    if dhex != "a":
        seed = zlib.crc32(f"complement2_flex|{rid}|{r}|{lgn}|{lge}|{dhex}".encode())
    gen = torch.Generator(device=dev); gen.manual_seed(seed); t0 = time.time(); rng = np.random.default_rng(seed)
    m = GohrNet(num_words=4, word_bits=32, depth=rec["depth"]).to(dev)
    m.load_state_dict(torch.load(f"results_v2/{rid}.pt", map_location=dev)); m.eval()
    dn = torch.tensor(_nibbles(int(dhex, 16)), device=dev); n = 1 << lgn
    E = CB.estimate(r, dn, int(round(2 ** lge)), gen)
    ri = lambda k: torch.randint(0, 16, (k, 16), device=dev, generator=gen)
    zt, st = {}, {}
    for real in (True, False):
        zs, ss = [], []
        for _ in range(max(1, n >> 18)):
            k = min(n, 1 << 18)
            k0, k1, p0 = ri(k), ri(k), ri(k); p1 = p0 ^ dn if real else ri(k)
            c0, c1 = mt.encrypt(p0, k0, k1, r), mt.encrypt(p1, k0, k1, r)
            with torch.no_grad():
                zs.append(m(torch.cat([mt.bits(c0), mt.bits(c1)], 1).float()).float().view(-1).double().cpu().numpy())
            ss.append(CB.stats(E, c0 ^ c1)["cols_nb"].double().cpu().numpy())
        zt[real], st[real] = np.concatenate(zs), np.concatenate(ss)
    h = n // 2
    s_tr = np.r_[st[True][:h], st[False][:h]]; z_tr = np.r_[zt[True][:h], zt[False][:h]]
    s_ho = np.r_[st[True][h:], st[False][h:]]; z_ho = np.r_[zt[True][h:], zt[False][h:]]
    y = np.r_[np.ones(h), np.zeros(h)]
    es, ez, esf = edges(s_tr, Bs), edges(z_tr, Bz), edges(s_tr, Bs * Bz)
    Ks, Kz, Ksf = len(es) + 1, len(ez) + 1, len(esf) + 1
    is_tr, is_ho = np.searchsorted(es, s_tr, "right"), np.searchsorted(es, s_ho, "right")
    iz_tr, iz_ho = np.searchsorted(ez, z_tr, "right"), np.searchsorted(ez, z_ho, "right")
    isf_tr, isf_ho = np.searchsorted(esf, s_tr, "right"), np.searchsorted(esf, s_ho, "right")
    lo_s, _ = cal(is_tr, y, is_ho, Ks)
    lo_sf, _ = cal(isf_tr, y, isf_ho, Ksf)
    lo_sz, _ = cal(is_tr * Kz + iz_tr, y, is_ho * Kz + iz_ho, Ks * Kz)
    lo_z, _ = cal(iz_tr, y, iz_ho, Kz)
    res = {}
    for name, lo in (("cal_s", lo_s), ("cal_s_fine", lo_sf), ("cal_sz", lo_sz), ("cal_z", lo_z), ("raw_s", s_ho)):
        res[name] = dict(loglik_per_pair=mll(lo, y) if name != "raw_s" else None, log2_NG=lng(lo[:h], lo[h:]))
    zm, zs_ = z_tr.mean(), z_tr.std()
    lo_a_s = fit_add([isf_tr], [Ksf], y)([isf_ho])
    lo_a_sz = fit_add([isf_tr, iz_tr], [Ksf, Kz], y)([isf_ho, iz_ho])
    lo_a_szl = fit_add([isf_tr], [Ksf], y, zlin=(z_tr - zm) / zs_)([isf_ho], (z_ho - zm) / zs_)
    sm, ss_ = s_tr.mean(), s_tr.std()
    S_tr, S_ho = (s_tr - sm) / ss_, (s_ho - sm) / ss_; Z_tr, Z_ho = (z_tr - zm) / zs_, (z_ho - zm) / zs_
    lo_a_sl = fit_add([isf_tr], [Ksf], y, zlin=S_tr)([isf_ho], S_ho)
    lo_a_slz = fit_add([isf_tr], [Ksf], y, zlin=np.c_[S_tr, Z_tr])([isf_ho], np.c_[S_ho, Z_ho])
    for name, lo in (("add_s", lo_a_s), ("add_sz", lo_a_sz), ("add_szlin", lo_a_szl), ("add_sl", lo_a_sl), ("add_slz", lo_a_slz)):
        res[name] = dict(loglik_per_pair=mll(lo, y), log2_NG=lng(lo[:h], lo[h:]))
    ga, gal, gna, g3, gn3 = [], [], [], [], []
    gl, gl_f, gn, gn_f = [], [], [], []
    for _ in range(200):
        i1 = rng.integers(0, h, h); i0 = h + rng.integers(0, h, h); ii = np.r_[i1, i0]
        gl.append(mll(lo_sz[ii], y) - mll(lo_s[ii], y)); gl_f.append(mll(lo_sz[ii], y) - mll(lo_sf[ii], y))
        gn.append(lng(lo_sz[i1], lo_sz[i0]) - lng(lo_s[i1], lo_s[i0])); gn_f.append(lng(lo_sz[i1], lo_sz[i0]) - lng(lo_sf[i1], lo_sf[i0]))
        ga.append(mll(lo_a_sz[ii], y) - mll(lo_a_s[ii], y)); gal.append(mll(lo_a_szl[ii], y) - mll(lo_a_s[ii], y))
        gna.append(lng(lo_a_sz[i1], lo_a_sz[i0]) - lng(lo_a_s[i1], lo_a_s[i0]))
        g3.append(mll(lo_a_slz[ii], y) - mll(lo_a_sl[ii], y)); gn3.append(lng(lo_a_slz[i1], lo_a_slz[i0]) - lng(lo_a_sl[i1], lo_a_sl[i0]))
    q = lambda a: [float(np.quantile(a, 0.025)), float(np.quantile(a, 0.975))]
    out = dict(run_id=rid, rounds=r, delta="0x" + dhex.lstrip("0x").zfill(16), seed_train=rec["seed"], depth=rec["depth"], n_per_class=n, log2_est=lge, seed=seed,
               bins_s=Ks, bins_z=Kz, bins_s_fine=Ksf, n_distinct_s=int(len(np.unique(s_tr))), results=res,
               gain_sz_vs_s=res["cal_sz"]["loglik_per_pair"] - res["cal_s"]["loglik_per_pair"], gain_sz_vs_s_ci95=q(gl),
               gain_sz_vs_s_fine=res["cal_sz"]["loglik_per_pair"] - res["cal_s_fine"]["loglik_per_pair"], gain_sz_vs_s_fine_ci95=q(gl_f),
               dNG_sz_vs_s=res["cal_sz"]["log2_NG"] - res["cal_s"]["log2_NG"], dNG_sz_vs_s_ci95=q(gn),
               dNG_sz_vs_s_fine=res["cal_sz"]["log2_NG"] - res["cal_s_fine"]["log2_NG"], dNG_sz_vs_s_fine_ci95=q(gn_f),
               version=3,
               gain_slz=res["add_slz"]["loglik_per_pair"] - res["add_sl"]["loglik_per_pair"], gain_slz_ci95=q(g3),
               dNG_slz=res["add_slz"]["log2_NG"] - res["add_sl"]["log2_NG"], dNG_slz_ci95=q(gn3),
               gain_add_sz=res["add_sz"]["loglik_per_pair"] - res["add_s"]["loglik_per_pair"], gain_add_sz_ci95=q(ga),
               gain_add_szlin=res["add_szlin"]["loglik_per_pair"] - res["add_s"]["loglik_per_pair"], gain_add_szlin_ci95=q(gal),
               dNG_add_sz=res["add_sz"]["log2_NG"] - res["add_s"]["log2_NG"], dNG_add_sz_ci95=q(gna),
               seconds=round(time.time() - t0, 1),
               git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    print(json.dumps(out)); open("analysis/complement2_flex.jsonl", "a").write(json.dumps(out) + "\n")

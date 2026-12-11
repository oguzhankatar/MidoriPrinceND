"""Does a network add anything to the col4 statistic? (GPU)

On 2^log2_n fresh pairs per class (one random key per pair, Delta_A), the network logit z and the col4 statistic s (tables
from 2^log2_est real pairs) are computed. The pairs are split into a training and a held-out half.
1. Deviance test: logistic regressions y ~ s and y ~ s + z fitted on the training half; the held-out log-likelihood gain of
   adding z (nats per pair and in total) and the training likelihood-ratio statistic 2*dLL (chi^2 with 1 df under
   "z adds nothing").
2. Criterion-matched combination: the direction theta of cos(theta) z' + sin(theta) s' (standardised) that maximises
   (m1 - m0) / (s1 + s0), i.e. minimises the Gaussian requirement of the threshold test, is chosen on the training half;
   log2 N_G of the combination and of s alone on the held-out half, and a bootstrap 95% interval (200 resamples of the
   held-out pairs) of their difference.
Usage: python -m scripts.complement2 <run_id> <rounds> <log2_n> <log2_est> [delta_hex, default a = Delta_A]
       -> analysis/complement2.jsonl"""
import sys, json, math, time, zlib, subprocess
import numpy as np, torch
from scipy.stats import norm, chi2
from nd.midori_torch import MidoriTorch, _nibbles
from nd.model import GohrNet
import scripts.classical_baselines as CB

Z = norm.ppf(0.99)
dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); mt = MidoriTorch(dev)


def lng(x1, x0):
    m1, m0, s1, s0 = x1.mean(), x0.mean(), x1.std(), x0.std()
    return math.log2(((Z * s0 + Z * s1) / (m1 - m0)) ** 2) if m1 > m0 else float("inf")


def logreg(X, y, iters=100):
    """Newton-Raphson logistic regression with intercept; returns weights and mean log-likelihood."""
    A = np.c_[X, np.ones(len(X))]; w = np.zeros(A.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(A @ w))); g = A.T @ (y - p); H = (A * (p * (1 - p))[:, None]).T @ A
        step = np.linalg.solve(H, g); w += step
        if np.abs(step).max() < 1e-10:
            break
    return w


def ll(w, X, y):
    a = np.c_[X, np.ones(len(X))] @ w
    return float(np.sum(y * a - np.logaddexp(0, a)))


if __name__ == "__main__":
    rid, r, lgn, lge = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    rec = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}[rid]
    assert rec["rep"] == "pair"
    seed = zlib.crc32(f"complement2|{rid}|{r}|{lgn}|{lge}".encode())
    dhex = sys.argv[5] if len(sys.argv) > 5 else "a"
    if dhex != "a":
        seed = zlib.crc32(f"complement2|{rid}|{r}|{lgn}|{lge}|{dhex}".encode())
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
    tr = lambda a: a[:h]; ho = lambda a: a[h:]
    Xtr = np.r_[np.c_[tr(zt[True]), tr(st[True])], np.c_[tr(zt[False]), tr(st[False])]]
    ytr = np.r_[np.ones(h), np.zeros(h)]
    Xho = np.r_[np.c_[ho(zt[True]), ho(st[True])], np.c_[ho(zt[False]), ho(st[False])]]
    yho = ytr.copy()
    mu, sd = Xtr.mean(0), Xtr.std(0); Xtr_s = (Xtr - mu) / sd; Xho_s = (Xho - mu) / sd
    w_s = logreg(Xtr_s[:, 1:], ytr); w_zs = logreg(Xtr_s, ytr)
    lr_train = 2 * (ll(w_zs, Xtr_s, ytr) - ll(w_s, Xtr_s[:, 1:], ytr))
    gain_ho = ll(w_zs, Xho_s, yho) - ll(w_s, Xho_s[:, 1:], yho)
    # criterion-matched direction
    th = np.linspace(0, math.pi, 721); best, bt = -1, 0
    z1, z0 = Xtr_s[:h], Xtr_s[h:]
    for t in th:
        c1 = math.cos(t) * z1[:, 0] + math.sin(t) * z1[:, 1]; c0 = math.cos(t) * z0[:, 0] + math.sin(t) * z0[:, 1]
        q = (c1.mean() - c0.mean()) / (c1.std() + c0.std())
        if q > best:
            best, bt = q, t
    comb = lambda X: math.cos(bt) * X[:, 0] + math.sin(bt) * X[:, 1]
    h1, h0 = Xho_s[:h], Xho_s[h:]
    ng_comb, ng_s, ng_z = lng(comb(h1), comb(h0)), lng(h1[:, 1], h0[:, 1]), lng(h1[:, 0], h0[:, 0])
    diffs = []
    for _ in range(200):
        i1 = rng.integers(0, h, h); i0 = rng.integers(0, h, h)
        diffs.append(lng(comb(h1[i1]), comb(h0[i0])) - lng(h1[i1, 1], h0[i0, 1]))
    out = dict(run_id=rid, rounds=r, delta="0x" + dhex.lstrip("0x").zfill(16), seed_train=rec["seed"], depth=rec["depth"], n_per_class=n, log2_est=lge, seed=seed,
               logistic_weights_std=dict(col4_only=w_s[:1].tolist(), net_and_col4=w_zs[:2].tolist()),
               lr_statistic_train=lr_train, lr_p_value=float(chi2.sf(max(lr_train, 0), 1)),
               heldout_loglik_gain_total=gain_ho, heldout_loglik_gain_per_pair=gain_ho / (2 * h),
               theta_deg=math.degrees(bt), weight_net=math.cos(bt), weight_col4=math.sin(bt),
               log2_NG_net=ng_z, log2_NG_col4=ng_s, log2_NG_comb=ng_comb,
               diff_comb_minus_col4=ng_comb - ng_s, diff_ci95=[float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975))],
               seconds=round(time.time() - t0, 1),
               git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    print(json.dumps(out)); open("analysis/complement2.jsonl", "a").write(json.dumps(out) + "\n")

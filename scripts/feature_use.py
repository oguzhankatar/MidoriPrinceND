"""What does a trained Midori64 network use? (GPU)
1. Permutation importance (on-manifold occlusion): the ciphertext nibbles (C_j, C'_j) of cell j (or of all four cells of
   column c) are permuted among pairs of the SAME class, so every input stays a valid sample of its class marginal and
   only the joint relation between that cell (column) and the rest is destroyed. Reported: accuracy drop (paired SE)
   and the change of log2 N_G.
2. Complement test: per pair, the network logit and the classical column statistic cols_nb (tables from
   scripts.classical_baselines, 2^log2_est fresh real pairs); logistic combination fitted on one half of the pairs,
   N_G of network, classical and combined statistic on the other half; within-class correlations.
3. Column substitution (mode "swap"): for each 16-bit column c, the real pairs get the ciphertext nibbles of column c
   from random pairs ("without c"), or keep only column c and take all other columns from random pairs ("only c");
   random pairs are unchanged. N_G of the network under each substitution, and N_G of the classical statistic of
   column c alone (log 2^16 q_c), measure how much of each column's information the network uses.
Fresh pairs, one random key per pair, 2^log2_n pairs per class.
Usage: python -m scripts.feature_use <run_id> <rounds> <log2_n> <log2_est> [swap|perm [delta_hex]] -> analysis/feature_use.jsonl
       (with "swap" only part 3 is computed and the record has mode "swap")"""
import sys, json, math, time, zlib, subprocess
import numpy as np, torch
from scipy.stats import norm
from nd.midori_torch import MidoriTorch, _nibbles
from nd.model import GohrNet
import scripts.classical_baselines as CB

Z = norm.ppf(0.99)
dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); mt = MidoriTorch(dev)


def ng(x1, x0):
    m1, m0, s1, s0 = x1.mean(), x0.mean(), x1.std(), x0.std()
    return math.log2(((Z * s0 + Z * s1) / (m1 - m0)) ** 2) if m1 > m0 else float("inf")


if __name__ == "__main__":
    rid, r, lgn, lge = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    rec = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}[rid]
    seed = zlib.crc32(f"feature_use|{rid}|{r}|{lgn}|{lge}".encode())
    dhex = sys.argv[6] if len(sys.argv) > 6 else "a"      # input difference (default Delta_A = 0xa in s15)
    if dhex != "a":
        seed = zlib.crc32(f"feature_use|{rid}|{r}|{lgn}|{lge}|{dhex}".encode())
    gen = torch.Generator(device=dev); gen.manual_seed(seed); t0 = time.time()
    m = GohrNet(num_words=4, word_bits=32, depth=rec["depth"]).to(dev)
    m.load_state_dict(torch.load(f"results_v2/{rid}.pt", map_location=dev)); m.eval()
    assert rec["rep"] in ("pair", "pair_swap", "pair_x13")
    sw = {"pair_swap": lambda b: torch.cat([b[:, 32:], b[:, :32]], 1),
          "pair_x13": lambda b: torch.cat([b[:, 0:16], b[:, 48:64], b[:, 32:48], b[:, 16:32]], 1)}.get(rec["rep"], lambda b: b)
    dn = torch.tensor(_nibbles(int(dhex, 16)), device=dev); n = 1 << lgn
    ri = lambda k: torch.randint(0, 16, (k, 16), device=dev, generator=gen)

    def make(real):
        k0, k1, p0 = ri(n), ri(n), ri(n); p1 = p0 ^ dn if real else ri(n)
        return mt.encrypt(p0, k0, k1, r), mt.encrypt(p1, k0, k1, r)

    def logit(c0, c1):
        X = torch.cat([sw(mt.bits(c0)), sw(mt.bits(c1))], 1).float()
        with torch.no_grad():
            return torch.cat([m(X[i:i + (1 << 18)]).float() for i in range(0, n, 1 << 18)])

    C = {True: make(True), False: make(False)}
    if len(sys.argv) > 5 and sys.argv[5] == "swap":
        base0 = logit(*C[False]).double().cpu().numpy()
        E = CB.estimate(r, dn, int(round(2 ** lge)), gen)
        out = dict(run_id=rid, rounds=r, seed_train=rec["seed"], tag=rec["tag"], depth=rec["depth"], n_per_class=n, seed=seed,
                   mode="swap", delta="0x" + dhex.lstrip("0x").zfill(16), log2_NG=ng(logit(*C[True]).double().cpu().numpy(), base0), columns_swap=[])
        R0, R1 = C[False]
        for c in range(4):
            cells = [4 * c + i for i in range(4)]; other = [j for j in range(16) if j not in cells]
            w0, w1 = C[True][0].clone(), C[True][1].clone()
            w0[:, cells] = R0[:, cells]; w1[:, cells] = R1[:, cells]
            o0, o1 = C[True][0].clone(), C[True][1].clone()
            o0[:, other] = R0[:, other]; o1[:, other] = R1[:, other]
            lq = E["lq"][c]
            sc1 = lq[CB.col_index(C[True][0] ^ C[True][1], c)].double().cpu().numpy()
            sc0 = lq[CB.col_index(R0 ^ R1, c)].double().cpu().numpy()
            out["columns_swap"].append(dict(column=c, log2_NG_without=ng(logit(w0, w1).double().cpu().numpy(), base0),
                                            log2_NG_only=ng(logit(o0, o1).double().cpu().numpy(), base0),
                                            log2_NG_classical_col=ng(sc1, sc0), capacity=E["cap_cols"][c]))
        out["git_commit"] = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        out["seconds"] = round(time.time() - t0, 1)
        open("analysis/feature_use.jsonl", "a").write(json.dumps(out) + chr(10))
        print(json.dumps(out)); sys.exit(0)
    base = {k: logit(*C[k]) for k in C}
    acc_base = 0.5 * ((base[True] > 0).float().mean() + (base[False] <= 0).float().mean()).item()
    ng_base = ng(base[True].double().cpu().numpy(), base[False].double().cpu().numpy())
    out = dict(run_id=rid, rounds=r, seed_train=rec["seed"], tag=rec["tag"], depth=rec["depth"], n_per_class=n, seed=seed,
               acc=acc_base, log2_NG=ng_base, cells=[], columns=[])
    if dhex != "a":
        out["delta"] = "0x" + dhex.lstrip("0x").zfill(16)
    for kind, groups in (("cells", [[j] for j in range(16)]), ("columns", [[4 * c + i for i in range(4)] for c in range(4)])):
        for g in groups:
            corr = []; z = {}
            for real in (True, False):
                c0, c1 = C[real][0].clone(), C[real][1].clone()
                perm = torch.randperm(n, device=dev, generator=gen)
                for j in g:
                    c0[:, j] = c0[perm, j]; c1[:, j] = c1[perm, j]
                z[real] = logit(c0, c1)
                ok_b = (base[real] > 0) if real else (base[real] <= 0)
                ok_p = (z[real] > 0) if real else (z[real] <= 0)
                corr.append((ok_b.float() - ok_p.float()))
            d = torch.cat(corr); drop = d.mean().item(); se = (d.std() / math.sqrt(d.numel())).item()
            out[kind].append(dict(group=g, acc_drop=drop, se=se,
                                  log2_NG=ng(z[True].double().cpu().numpy(), z[False].double().cpu().numpy())))
    # complement test
    E = CB.estimate(r, dn, int(round(2 ** lge)), gen)
    s = {k: CB.stats(E, C[k][0] ^ C[k][1])["cols_nb"].double().cpu().numpy() for k in C}
    zt = {k: base[k].double().cpu().numpy() for k in C}
    h = n // 2
    X1 = np.stack([zt[True], s[True]], 1); X0 = np.stack([zt[False], s[False]], 1)
    Xtr = torch.tensor(np.concatenate([X1[:h], X0[:h]]), device=dev); ytr = torch.tensor(np.r_[np.ones(h), np.zeros(h)], device=dev)
    mu, sd = Xtr.mean(0), Xtr.std(0)
    w = torch.zeros(3, dtype=torch.float64, device=dev, requires_grad=True)
    opt = torch.optim.LBFGS([w], max_iter=200, line_search_fn="strong_wolfe")
    def closure():
        opt.zero_grad(); zz = ((Xtr - mu) / sd) @ w[:2] + w[2]
        loss = torch.nn.functional.binary_cross_entropy_with_logits(zz, ytr); loss.backward(); return loss
    opt.step(closure)
    wc = w.detach(); comb = lambda X: (((torch.tensor(X, device=dev) - mu) / sd) @ wc[:2] + wc[2]).cpu().numpy()
    out["complement"] = dict(log2_est=lge, log2_NG_net=ng(zt[True][h:], zt[False][h:]), log2_NG_cols=ng(s[True][h:], s[False][h:]),
                             log2_NG_combined=ng(comb(X1[h:]), comb(X0[h:])), weights_std=wc[:2].tolist(),
                             corr_real=float(np.corrcoef(zt[True], s[True])[0, 1]), corr_random=float(np.corrcoef(zt[False], s[False])[0, 1]),
                             cap_cols=E["cap_cols"])
    out["git_commit"] = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    out["seconds"] = round(time.time() - t0, 1)
    open("analysis/feature_use.jsonl", "a").write(json.dumps(out) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("cells",)}))

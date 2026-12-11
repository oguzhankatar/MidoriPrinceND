"""Train/evaluate a neural distinguisher.
Example:
  python -m nd.train --cipher speck32_64 --rounds 5 --n-train 1000000 --n-val 100000 --n-test 1000000 --epochs 10 --seed 0
Protocol: train/val/test come from disjoint RNG streams (seed*3, seed*3+1, seed*3+2) -> the test set is fresh data
never used for training or model selection. Results are appended to <out>/results.jsonl.
Options: --rep {pair,pair_diff,diff}; --init <checkpoint> (warm start / staged training); --lr-high/--lr-low;
multi-pair accuracy (independent-pair combination of log-likelihood ratios, m = 2,4,8,16) is reported on the test set.
From 2026-12-08 on, the validation AUC and loss are recorded for every epoch, and --save-epochs keeps the weights of
every epoch; neither changes the training or the selection of the epoch with the highest validation accuracy.
Provenance (since commit after cc33802): every record carries run_id, UTC time, git commit + dirty flag, SHA-256 of
nd/*.py, class counts, Wilson CI (accuracy) and DeLong CI (AUC). Test logits+labels are saved as <out>/scores/<run_id>.npz.
A second, common test set (fixed seed --common-seed, identical for all seeds of a configuration) is also evaluated.
"""
import argparse, json, time, pathlib, math, hashlib, subprocess, uuid, datetime
import numpy as np
import torch
import torch.nn as nn
from .ciphers import CIPHERS
from .data import make_dataset, n_words, REPS
from .model import GohrNet
from .stats import wilson_ci, auc_delong

ROOT = pathlib.Path(__file__).resolve().parent.parent


def provenance():
    def git(*a):
        try:
            return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
        except Exception:
            return None
    files = sorted((ROOT / "nd").glob("*.py"))
    sha = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    dirty = git("status", "--porcelain", "--", "nd", "scripts", "tests")
    return dict(git_commit=git("rev-parse", "HEAD"), git_dirty=bool(dirty), git_dirty_files=dirty or "",
                code_sha256=sha)


def full_metrics(z, y, platt=None):
    """Point metrics + test-sampling uncertainty for one trained model on one test set."""
    zz = z.numpy() if hasattr(z, "numpy") else np.asarray(z)
    yhat = (zz > 0).astype(np.uint8)  # sigmoid(z) > 0.5  <=>  z > 0
    k = int((yhat == y).sum()); n = len(y)
    d = auc_delong(zz, y)
    out = dict(acc=k / n, acc_wilson95=list(wilson_ci(k, n)), n=n, n_pos=d["n_pos"], n_neg=d["n_neg"],
               tpr=float(yhat[y == 1].mean()), tnr=float(1 - yhat[y == 0].mean()),
               auc=d["auc"], auc_se_delong=d["se"], auc_delong95=list(d["ci95"]))
    return out


def cyclic_lr(epoch, n_cycle=10, hi=2e-3, lo=1e-4):
    # Gohr 2019, p. 12: l_i = lo + ((n - i) mod (n+1)) / n * (hi - lo), n = n_cycle - 1
    n = n_cycle - 1
    return lo + ((n - epoch) % (n + 1)) / n * (hi - lo)


def multi_pair_acc(p, y, m, rng):
    """Combine m independent single-pair predictions of the same class by summing log-likelihood ratios.
    Uses disjoint groups of m test samples per class (as in the 'multiple pairs under independence' setting)."""
    eps = 1e-7; llr = np.log((p + eps) / (1 - p + eps))
    accs = []
    for cls in (0, 1):
        v = llr[y == cls]; rng.shuffle(v); g = len(v) // m
        s = v[:g * m].reshape(g, m).sum(axis=1)
        accs.append(((s > 0) == bool(cls)).mean())
    return float(np.mean(accs))


@torch.no_grad()
def logits_of(model, X, dev, bs=50000):
    model.eval(); out = []
    for i in range(0, len(X), bs):
        out.append(model(torch.from_numpy(X[i:i + bs]).to(dev, non_blocking=True).float()).cpu())
    return torch.cat(out).double()


def fit_platt(z, y):
    """Platt scaling p = sigmoid(a*z + b), fitted on validation logits (never on test)."""
    a = torch.ones(1, dtype=torch.float64, requires_grad=True); b = torch.zeros(1, dtype=torch.float64, requires_grad=True)
    yt = torch.from_numpy(y.astype(np.float64)); opt = torch.optim.LBFGS([a, b], max_iter=100)
    def closure():
        opt.zero_grad(); l = nn.functional.binary_cross_entropy_with_logits(a * z + b, yt); l.backward(); return l
    opt.step(closure)
    return float(a.item()), float(b.item())


@torch.no_grad()
def evaluate(model, X, y, dev, bs=50000, multi=(2, 4, 8, 16), platt=None):
    z = logits_of(model, X, dev, bs)
    p = torch.sigmoid(z).numpy(); yhat = (p > 0.5).astype(np.uint8)
    acc = float((yhat == y).mean())
    tpr = float(yhat[y == 1].mean()); tnr = float(1 - yhat[y == 0].mean())
    ci = 1.96 * math.sqrt(acc * (1 - acc) / len(y))
    order = np.argsort(p); ranks = np.empty(len(p), dtype=np.float64); ranks[order] = np.arange(1, len(p) + 1)
    n1 = int(y.sum()); n0 = len(y) - n1
    auc = float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
    mp = {str(m): multi_pair_acc(p, y, m, np.random.default_rng(0)) for m in multi}
    loss = float(nn.functional.binary_cross_entropy_with_logits(z, torch.from_numpy(y.astype(np.float64))))
    res = dict(acc=acc, acc_ci95=ci, tpr=tpr, tnr=tnr, auc=auc, loss=loss, multi_pair_raw=mp)
    if platt is not None and multi:
        pc = torch.sigmoid(platt[0] * z + platt[1]).numpy()
        res["platt"] = list(platt)
        res["multi_pair_calibrated"] = {str(m): multi_pair_acc(pc, y, m, np.random.default_rng(0)) for m in multi}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cipher", default="speck32_64", choices=list(CIPHERS))
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--delta", default="0x0040,0x0000")
    ap.add_argument("--rep", default="pair", choices=REPS)
    ap.add_argument("--n-train", type=int, default=10**6)
    ap.add_argument("--n-val", type=int, default=10**5)
    ap.add_argument("--n-test", type=int, default=10**6)
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--bs", type=int, default=5000)
    ap.add_argument("--depth", type=int, default=10)
    ap.add_argument("--wd", type=float, default=1e-5)
    ap.add_argument("--lr-high", type=float, default=2e-3)
    ap.add_argument("--lr-low", type=float, default=1e-4)
    ap.add_argument("--init", default=None, help="checkpoint to warm-start from (same rep/cipher)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--common-seed", type=int, default=10_000_019, help="seed of the shared test set (all seeds)")
    ap.add_argument("--tag", default="")
    ap.add_argument("--out", default="results")
    ap.add_argument("--save-epochs", action="store_true",
                    help="also save the weights after every epoch to <out>/epochs/<run_id>_ep<e>.pt (checkpoint-selection study)")
    a = ap.parse_args()
    run_id = uuid.uuid4().hex[:12]
    started = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    prov = provenance()

    torch.manual_seed(a.seed); np.random.seed(a.seed)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    c = CIPHERS[a.cipher]; delta = tuple(int(d, 16) for d in a.delta.split(","))
    t0 = time.time()
    Xtr, ytr = make_dataset(c, a.n_train, a.rounds, delta, seed=a.seed * 3, rep=a.rep)
    Xva, yva = make_dataset(c, a.n_val, a.rounds, delta, seed=a.seed * 3 + 1, rep=a.rep)
    Xte, yte = make_dataset(c, a.n_test, a.rounds, delta, seed=a.seed * 3 + 2, rep=a.rep)
    Xcm, ycm = make_dataset(c, a.n_test, a.rounds, delta, seed=a.common_seed, rep=a.rep)
    t_data = time.time() - t0

    model = GohrNet(num_words=n_words(c, a.rep), word_bits=c.WORD, depth=a.depth).to(dev)
    if a.init:
        model.load_state_dict(torch.load(a.init, map_location=dev))
    opt = torch.optim.Adam(model.parameters(), lr=a.lr_high, weight_decay=a.wd)
    lossf = nn.BCEWithLogitsLoss()
    Xtr_t = torch.from_numpy(Xtr).to(dev); ytr_t = torch.from_numpy(ytr).to(dev).float()
    best, best_state, hist = -1, None, []
    t1 = time.time()
    for ep in range(a.epochs):
        for g in opt.param_groups: g["lr"] = cyclic_lr(ep, hi=a.lr_high, lo=a.lr_low)
        model.train(); perm = torch.randperm(len(Xtr_t), device=dev); tot = 0.0
        for i in range(0, len(perm), a.bs):
            idx = perm[i:i + a.bs]
            loss = lossf(model(Xtr_t[idx].float()), ytr_t[idx])
            opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); tot += loss.item() * len(idx)
        va = evaluate(model, Xva, yva, dev, multi=())
        hist.append(dict(epoch=ep, loss=tot / len(perm), val_acc=va["acc"], val_auc=va["auc"], val_loss=va["loss"]))
        if a.save_epochs:
            (pathlib.Path(a.out) / "epochs").mkdir(parents=True, exist_ok=True)
            torch.save(model.state_dict(), pathlib.Path(a.out) / "epochs" / f"{run_id}_ep{ep}.pt")
        print(f"ep {ep:3d} loss {tot/len(perm):.4f} val_acc {va['acc']:.4f}", flush=True)
        if va["acc"] > best:
            best = va["acc"]; best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
    t_train = time.time() - t1
    model.load_state_dict(best_state)
    platt = fit_platt(logits_of(model, Xva, dev), yva)
    te = evaluate(model, Xte, yte, dev, platt=platt)
    z_te = logits_of(model, Xte, dev); z_cm = logits_of(model, Xcm, dev)
    te_full = full_metrics(z_te, yte); cm_full = full_metrics(z_cm, ycm)
    out = pathlib.Path(a.out); (out / "scores").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "scores" / f"{run_id}.npz", test_logits=z_te.numpy().astype(np.float32), test_labels=yte,
                        common_logits=z_cm.numpy().astype(np.float32), common_labels=ycm)
    rec = dict(run_id=run_id, started_utc=started, **prov, common_seed=a.common_seed,
               test_full=te_full, common_test_full=cm_full, scores_file=f"scores/{run_id}.npz",
               cipher=a.cipher, rounds=a.rounds, delta=a.delta, rep=a.rep, seed=a.seed, tag=a.tag, init=a.init,
               n_train=a.n_train, n_val=a.n_val, n_test=a.n_test, epochs=a.epochs, depth=a.depth,
               lr=[a.lr_high, a.lr_low], best_val_acc=best, test=te,
               params=sum(p.numel() for p in model.parameters()), t_data_s=round(t_data, 1),
               t_train_s=round(t_train, 1), device=torch.cuda.get_device_name(0) if dev.type == "cuda" else "cpu",
               torch=torch.__version__, history=hist)
    rec["finished_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    with open(out / "results.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
    torch.save(best_state, out / f"{run_id}.pt")
    print(json.dumps({k: rec[k] for k in ["run_id", "git_commit", "git_dirty", "cipher", "rounds", "rep", "seed", "tag",
                                          "best_val_acc", "test_full", "common_test_full", "t_train_s"]}))


if __name__ == "__main__":
    main()

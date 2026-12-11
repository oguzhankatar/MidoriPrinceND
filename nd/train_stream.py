"""Train a Midori64 or PRINCE neural distinguisher on FRESH data every epoch (generated on the GPU by nd/midori_torch.py
or nd/prince_torch.py; --cipher, default midori64).
Differences to nd/train.py: the training set is not fixed; epoch e draws n_per_epoch new samples from a CUDA generator
seeded with seed*100003+e (fresh keys and plaintexts). Validation, own test and common test sets are generated exactly
as in nd/train.py (numpy, seeds seed*3+1, seed*3+2, common seed), so evaluation is identical and comparable.
Example: python -m nd.train_stream --rounds 6 --delta 0x00000000,0x0000000a --n-per-epoch 10000000 --epochs 40 \
         --init results_v2/<5-round run>.pt --lr-high 1e-4 --lr-low 1e-5 --out results_v2 --tag stream"""
import argparse, json, time, pathlib, uuid, datetime
import numpy as np, torch, torch.nn as nn
from .ciphers import CIPHERS
from .data import make_dataset, n_words, REPS
from .model import GohrNet
from .midori_torch import MidoriTorch, delta_nibbles
from .prince_torch import PrinceTorch
from .train import provenance, fit_platt, evaluate, logits_of, full_metrics, cyclic_lr


def batch(mt, n, r, delta_nib, rep, gen):
    """Fresh Gohr-style batch for either cipher (the same draws as MidoriTorch.batch): label 1 = (P, P xor delta),
    label 0 = (P, random), random key per sample."""
    ri = lambda: torch.randint(0, 16, (n, 16), device=mt.dev, generator=gen)
    y = torch.randint(0, 2, (n,), device=mt.dev, generator=gen)
    k0, k1, p0, rnd = ri(), ri(), ri(), ri()
    p1 = torch.where(y.unsqueeze(1) == 1, p0 ^ delta_nib, rnd)
    c0, c1 = mt.encrypt(p0, k0, k1, r), mt.encrypt(p1, k0, k1, r)
    parts = {"pair": [c0, c1], "pair_diff": [c0, c1, c0 ^ c1], "diff": [c0 ^ c1]}[rep]
    return torch.cat([mt.bits(c) for c in parts], 1).float(), y.float()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cipher", default="midori64", choices=["midori64", "prince"])
    ap.add_argument("--rounds", type=int, required=True)
    ap.add_argument("--delta", required=True)
    ap.add_argument("--rep", default="pair", choices=REPS)
    ap.add_argument("--n-per-epoch", type=int, default=10**7)
    ap.add_argument("--n-val", type=int, default=10**6)
    ap.add_argument("--n-test", type=int, default=10**6)
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--bs", type=int, default=5000)
    ap.add_argument("--chunk", type=int, default=1 << 20)
    ap.add_argument("--depth", type=int, default=10)
    ap.add_argument("--wd", type=float, default=1e-5)
    ap.add_argument("--lr-high", type=float, default=2e-3)
    ap.add_argument("--lr-low", type=float, default=1e-4)
    ap.add_argument("--init", default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--common-seed", type=int, default=10_000_019)
    ap.add_argument("--tag", default="stream")
    ap.add_argument("--out", default="results_v2")
    a = ap.parse_args()
    run_id = uuid.uuid4().hex[:12]
    started = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    prov = provenance()
    torch.manual_seed(a.seed); np.random.seed(a.seed)
    dev = torch.device("cuda"); c = CIPHERS[a.cipher]
    delta = tuple(int(d, 16) for d in a.delta.split(",")); dn = delta_nibbles(delta, dev)
    mt = MidoriTorch(dev) if a.cipher == "midori64" else PrinceTorch(dev)
    t0 = time.time()
    Xva, yva = make_dataset(c, a.n_val, a.rounds, delta, seed=a.seed * 3 + 1, rep=a.rep)
    Xte, yte = make_dataset(c, a.n_test, a.rounds, delta, seed=a.seed * 3 + 2, rep=a.rep)
    Xcm, ycm = make_dataset(c, a.n_test, a.rounds, delta, seed=a.common_seed, rep=a.rep)
    t_data = time.time() - t0
    model = GohrNet(num_words=n_words(c, a.rep), word_bits=c.WORD, depth=a.depth).to(dev)
    if a.init: model.load_state_dict(torch.load(a.init, map_location=dev))
    opt = torch.optim.Adam(model.parameters(), lr=a.lr_high, weight_decay=a.wd)
    lossf = nn.BCEWithLogitsLoss()
    best, best_state, hist = -1, None, []
    va0 = evaluate(model, Xva, yva, dev, multi=())["acc"] if a.init else None
    if a.init:
        best, best_state = va0, {k: v.detach().clone() for k, v in model.state_dict().items()}
        print(f"init val_acc {va0:.4f}", flush=True)
    t1 = time.time()
    for ep in range(a.epochs):
        for g in opt.param_groups: g["lr"] = cyclic_lr(ep, hi=a.lr_high, lo=a.lr_low)
        gen = torch.Generator(device=dev); gen.manual_seed(a.seed * 100003 + ep)
        model.train(); tot, seen = 0.0, 0
        while seen < a.n_per_epoch:
            n = min(a.chunk, a.n_per_epoch - seen)
            X, y = batch(mt, n, a.rounds, dn, a.rep, gen)
            for i in range(0, n, a.bs):
                loss = lossf(model(X[i:i + a.bs]), y[i:i + a.bs])
                opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); tot += loss.item() * len(y[i:i + a.bs])
            seen += n
        va = evaluate(model, Xva, yva, dev, multi=())
        hist.append(dict(epoch=ep, loss=tot / seen, val_acc=va["acc"], val_auc=va["auc"], val_loss=va["loss"]))
        print(f"ep {ep:3d} loss {tot/seen:.5f} val_acc {va['acc']:.5f}", flush=True)
        if va["acc"] > best:
            best = va["acc"]; best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
    t_train = time.time() - t1
    model.load_state_dict(best_state)
    platt = fit_platt(logits_of(model, Xva, dev), yva)
    te = evaluate(model, Xte, yte, dev, platt=platt)
    z_te = logits_of(model, Xte, dev); z_cm = logits_of(model, Xcm, dev)
    out = pathlib.Path(a.out); (out / "scores").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "scores" / f"{run_id}.npz", test_logits=z_te.numpy().astype(np.float32), test_labels=yte,
                        common_logits=z_cm.numpy().astype(np.float32), common_labels=ycm)
    rec = dict(run_id=run_id, started_utc=started, **prov, common_seed=a.common_seed,
               test_full=full_metrics(z_te, yte), common_test_full=full_metrics(z_cm, ycm), scores_file=f"scores/{run_id}.npz",
               cipher=a.cipher, rounds=a.rounds, delta=a.delta, rep=a.rep, seed=a.seed, tag=a.tag, init=a.init,
               stream=True, n_per_epoch=a.n_per_epoch, n_train=a.n_per_epoch * a.epochs, n_val=a.n_val, n_test=a.n_test,
               epochs=a.epochs, depth=a.depth, lr=[a.lr_high, a.lr_low], init_val_acc=va0, best_val_acc=best, test=te,
               params=sum(p.numel() for p in model.parameters()), t_data_s=round(t_data, 1), t_train_s=round(t_train, 1),
               device=torch.cuda.get_device_name(0), torch=torch.__version__, history=hist)
    rec["finished_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    with open(out / "results.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
    torch.save(best_state, out / f"{run_id}.pt")
    print(json.dumps({k: rec[k] for k in ["run_id", "git_commit", "git_dirty", "rounds", "seed", "tag", "init_val_acc",
                                          "best_val_acc", "test_full", "t_train_s"]}))


if __name__ == "__main__":
    main()

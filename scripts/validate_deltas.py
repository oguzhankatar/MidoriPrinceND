"""Neural validation of bias-score-ranked input differences (same small budget for all).
Usage: python -m scripts.validate_deltas <cipher> <rounds_csv> <n_train> <epochs> <seeds> <name=hex64> ...
Example: python -m scripts.validate_deltas midori64 4,5 200000 4 2 n6=a=000000a000000000 n15=2=0000000000000002
Output: probes/validate_<cipher>.jsonl"""
import sys, json, time, pathlib
from nd.ciphers import CIPHERS
from scripts.probe import quick

cname = sys.argv[1]; c = CIPHERS[cname]
rounds = [int(x) for x in sys.argv[2].split(",")]
n_tr, ep, seeds = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
cands = []
for a in sys.argv[6:]:
    name, hx = a.rsplit("=", 1); v = int(hx, 16)
    cands.append((name, ((v >> 32) & 0xFFFFFFFF, v & 0xFFFFFFFF), hx))
out = pathlib.Path("probes"); out.mkdir(exist_ok=True)
f = open(out / f"validate_{cname}.jsonl", "a")
for r in rounds:
    for name, d, hx in cands:
        for s in range(seeds):
            t = time.time(); res = quick(c, r, d, n_tr=n_tr, n_te=200_000, ep=ep, seed=s)
            rec = dict(cipher=cname, rounds=r, name=name, delta=hx, seed=s, n_train=n_tr, epochs=ep, **res,
                       sec=round(time.time() - t, 1))
            f.write(json.dumps(rec) + "\n"); f.flush()
            print(f"r={r} {name:10s} seed={s} acc={res['acc']:.4f} ±{res['acc_ci95']:.4f} auc={res['auc']:.4f}", flush=True)

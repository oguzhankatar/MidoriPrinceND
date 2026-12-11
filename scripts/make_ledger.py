"""Complete run ledger (every training run made in this project, including pilots, smoke tests and the stopped
six-round run), with the success rule and the failure mode of every run that did not learn.

Success: on the own test set (10^6 pairs, never used for selection), mean logit of real pairs minus mean logit
of random pairs > 3 standard errors (one-sided p < 0.0013 for a model without skill). The earlier rule (v1:
best validation accuracy > 0.5015) is kept for comparison; its null rate is inflated by the maximum over 20 epochs.
Failure modes: 'constant' (one class predicted for > 99% of test pairs), 'overfit' (validation accuracy never above
0.5015 while the training loss fell below 0.68), 'chance' (validation accuracy never above 0.5015), 'collapse' (validation accuracy above 0.5015 in some epoch but the selected model fails the test rule).
Also: Clopper-Pearson 95% intervals of success rates per configuration, SHA-256 of every model file.
Usage: python -m scripts.make_ledger
Output: analysis/run_ledger.csv, analysis/run_ledger.md, analysis/model_hashes.txt"""
import json, math, hashlib, pathlib, csv
import numpy as np
from scipy.stats import beta

ROOT = pathlib.Path(".")


def cp(k, n):
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return lo, hi


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


rows = []
for l in open("results_v2/results.jsonl"):
    r = json.loads(l); t = r["test"]; tf = r.get("test_full", {})
    d = np.load(f"results_v2/scores/{r['run_id']}.npz")
    z, y = d["test_logits"].astype(np.float64), d["test_labels"]
    z1, z0 = z[y == 1], z[y == 0]
    se = math.sqrt(z1.var() / len(z1) + z0.var() / len(z0))
    zstat = (z1.mean() - z0.mean()) / se if se > 0 else 0.0
    pos_rate = float((z > 0).mean())
    hist = [h.get("val_acc") for h in r.get("history", []) if isinstance(h, dict)]
    ok_test = zstat > 3; ok_val = r["best_val_acc"] > 0.5015
    mode = ""
    if not ok_test:
        if pos_rate > 0.99 or pos_rate < 0.01: mode = "constant"
        elif hist and max(hist) <= 0.5015:
            losses = [h.get("loss") for h in r.get("history", []) if isinstance(h, dict) and h.get("loss") is not None]
            mode = "overfit" if losses and min(losses) < 0.68 else "chance"
        else: mode = "collapse"
    rows.append(dict(run_id=r["run_id"], dir="results_v2", tag=r["tag"], cipher=r["cipher"], rounds=r["rounds"], delta=r["delta"],
                     rep=r["rep"], seed=r["seed"], depth=r["depth"], n_train=r["n_train"], epochs=r["epochs"],
                     init=r.get("init") or "", acc=t["acc"], bal_acc=0.5 * (t["tpr"] + t["tnr"]), tpr=t["tpr"], tnr=t["tnr"],
                     auc=tf.get("auc", t["auc"]), best_val=r["best_val_acc"], z_test=round(zstat, 2), pos_rate=round(pos_rate, 4),
                     success_test=int(ok_test), success_val_v1=int(ok_val), failure_mode=mode,
                     git_commit=r.get("git_commit", ""), git_dirty=r.get("git_dirty", ""), status="reported",
                     sha256=sha(f"results_v2/{r['run_id']}.pt")))
EXCL = []
for d, reason in (("results_midori", "pilot runs before the final protocol (same settings, superseded by tag main)"),
                  ("results_smoke", "smoke tests of the pipeline (2-3 epochs, 10^5-2*10^5 pairs)"),
                  ("results_baseline", "Speck32/64 sanity check of the training code")):
    for l in open(f"{d}/results.jsonl"):
        r = json.loads(l); t = r.get("test", {})
        EXCL.append(dict(dir=d, cipher=r.get("cipher"), rounds=r.get("rounds"), rep=r.get("rep") or "pair", seed=r.get("seed"),
                         n_train=r.get("n_train"), epochs=r.get("epochs"), acc=t.get("acc") if isinstance(t, dict) else None,
                         reason=reason))
EXCL.append(dict(dir="queue_logs/m64_r6_stream_from_r5s3_s0.log", cipher="midori64", rounds=6, rep="pair", seed=0,
                 n_train="10^7 fresh per epoch", epochs="8 (stopped)", acc=None,
                 reason="direct six-round training with fresh data, warm start from the 5-round seed-3 model; loss at ln 2 for 8 epochs; stopped"))
keys = list(rows[0].keys())
with open("analysis/run_ledger.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
with open("analysis/model_hashes.txt", "w") as f:
    for r in rows: f.write(f"{r['sha256']}  results_v2/{r['run_id']}.pt\n")
    for pt in sorted(pathlib.Path("results_baseline").glob("*.pt")):
        f.write(f"{sha(pt)}  results_baseline/{pt.name}\n")
# summary per configuration
conf = {}
for r in rows:
    k = (r["cipher"], r["rounds"], r["tag"], r["delta"], r["rep"], r["depth"], r["n_train"], r["epochs"])
    conf.setdefault(k, []).append(r)
L = ["# Run ledger", "",
     "Success rule: own-test mean-logit difference z > 3; earlier rule (v1): best validation accuracy > 0.5015.", "",
     "| cipher | rounds | tag | Delta | input | depth | train pairs | epochs | runs | success (test rule) | CP 95% | success (v1 rule) | balanced acc. of successful runs | failure modes |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for k, rs in conf.items():
    n = len(rs); s = sum(r["success_test"] for r in rs); sv = sum(r["success_val_v1"] for r in rs)
    lo, hi = cp(s, n); ba = [r["bal_acc"] for r in rs if r["success_test"]]
    fm = ", ".join(f"s{r['seed']}: {r['failure_mode']}" for r in rs if r["failure_mode"])
    L.append(f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {k[4]} | {k[5]} | {k[6]} | {k[7]} | {n} | {s}/{n} | [{lo:.3f}, {hi:.3f}] | {sv}/{n} | "
             + (f"{min(ba):.4f}–{max(ba):.4f}" if ba else "—") + f" | {fm or '—'} |")
L += ["", "## Runs not in the main ledger", "", "| location | cipher | rounds | input | seed | train pairs | epochs | test acc. | reason |", "|---|---|---|---|---|---|---|---|---|"]
for e in EXCL:
    L.append(f"| {e['dir']} | {e['cipher']} | {e['rounds']} | {e['rep']} | {e['seed']} | {e['n_train']} | {e['epochs']} | {e['acc'] if e['acc'] is not None else '—'} | {e['reason']} |")
L += ["", "## All reported runs", "", "| run | tag | cipher | r | Delta | input | seed | depth | acc | bal. acc | AUC | z_test | success | failure mode | commit |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    L.append(f"| {r['run_id']} | {r['tag']} | {r['cipher']} | {r['rounds']} | {r['delta']} | {r['rep']} | {r['seed']} | {r['depth']} | {r['acc']:.4f} | {r['bal_acc']:.4f} | {r['auc']:.4f} | {r['z_test']} | {r['success_test']} | {r['failure_mode'] or '—'} | {str(r['git_commit'])[:7]} |")
open("analysis/run_ledger.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L[:len(conf) + 6]))
disagree = [r for r in rows if r["success_test"] != r["success_val_v1"]]
print("rule disagreements:", [(r["run_id"], r["tag"], r["seed"], r["z_test"], r["best_val"]) for r in disagree])

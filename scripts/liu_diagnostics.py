"""Training diagnostics of the five-round Midori64 runs with Delta_L (Liu et al.'s input difference), next to the main
configuration with Delta_A (CPU, from the stored records): per run the best validation accuracy and its epoch, the
training loss of the first and last epochs and its minimum, the own-test z of the success rule, the test accuracy and
AUC, and the failure mode as in scripts/make_ledger.py.
Usage: python -m scripts.liu_diagnostics   -> analysis/liu_diagnostics.json, analysis/liu_diagnostics.md"""
import json, math
import numpy as np

DL, DA = "0x00000000,0x00000002", "0x00000000,0x0000000a"
rows = []
for l in open("results_v2/results.jsonl"):
    r = json.loads(l)
    if r["cipher"] != "midori64" or r["rounds"] != 5 or r["delta"] not in (DL, DA):
        continue
    if r["delta"] == DA and r["tag"] != "main":
        continue
    d = np.load(f"results_v2/scores/{r['run_id']}.npz")
    z, y = d["test_logits"].astype(np.float64), d["test_labels"]
    z1, z0 = z[y == 1], z[y == 0]
    zs = (z1.mean() - z0.mean()) / math.sqrt(z1.var() / len(z1) + z0.var() / len(z0))
    h = r["history"]; va = [e["val_acc"] for e in h]; lo = [e["loss"] for e in h]
    pos = float((z > 0).mean())
    if zs > 3: mode = ""
    elif pos > 0.99 or pos < 0.01: mode = "constant"
    elif max(va) <= 0.5015: mode = "overfit" if min(lo) < 0.68 else "chance"
    else: mode = "collapse"
    rows.append(dict(run_id=r["run_id"], delta="Delta_L" if r["delta"] == DL else "Delta_A", tag=r["tag"], rep=r["rep"],
                     depth=r["depth"], epochs=r["epochs"], n_train=r["n_train"], seed=r["seed"],
                     best_val_acc=max(va), best_epoch=int(np.argmax(va)), loss_first=lo[0], loss_last=lo[-1],
                     loss_min=min(lo), z_test=float(zs), test_acc=r["test"]["acc"], test_auc=r["test_full"]["auc"],
                     success=int(zs > 3), failure_mode=mode))
json.dump(rows, open("analysis/liu_diagnostics.json", "w"), indent=1)
L = ["| Delta | tag | input | depth | epochs | seed | best val. acc. (epoch) | train loss first / last / min | z (test) | test AUC | outcome |",
     "|---|---|---|---|---|---|---|---|---|---|---|"]
for x in sorted(rows, key=lambda x: (x["delta"] != "Delta_L", x["tag"], x["seed"])):
    L.append(f"| {x['delta']} | {x['tag']} | {x['rep']} | {x['depth']} | {x['epochs']} | {x['seed']} | {x['best_val_acc']:.4f} ({x['best_epoch']}) | "
             f"{x['loss_first']:.4f} / {x['loss_last']:.4f} / {x['loss_min']:.4f} | {x['z_test']:.2f} | {x['test_auc']:.4f} | "
             f"{'learned' if x['success'] else x['failure_mode']} |")
open("analysis/liu_diagnostics.md", "w").write("\n".join(L) + "\n")
print("\n".join(L))

"""Comparison of the reproduced queue_25 records (scripts/queue_30_reproduce.sh) with the original records (CPU).

For every output of queue_25: the original (main checkout) and the reproduction (worktree). JSON files are compared
leaf by leaf (numbers: exact equality, largest absolute and relative difference; other leaves: equality); timing and
provenance fields are ignored. For JSONL files to which the scripts append, each new line of the worktree copy is
matched with the original line of the same parameters (all string, integer and boolean fields except timing and
provenance; first unused match), and the matched pairs are compared in the same way. The Speck32/64 records are
compared through their test accuracies.
Usage: python -m scripts.repro_compare <worktree dir> -> analysis/repro_queue25.json, analysis/repro_queue25.md"""
import math, sys, json, os, subprocess

W = sys.argv[1]
SKIP = {"seconds", "git_commit", "git_dirty", "git_dirty_files", "time", "started_utc", "finished_utc", "t_data_s",
        "t_train_s", "device", "torch", "code_sha256", "elapsed", "wall_s", "run_id", "scores_file"}
JSON = ["probes/bias_midori64.jsonl:w", "probes/bias_prince.jsonl:w", "analysis/prefix_probability.json",
        "analysis/dl_check_perkey_r5.json", "analysis/dl_perkey_gpu_r6.json", "analysis/dl_perkey_gpu_r5_validation.json",
        "analysis/dl_localize_r5.json", "analysis/dl_mechanism_r5.json", "analysis/dl_readings.json",
        "analysis/dl_s13_fixed_r6.json", "analysis/dl_exact_r5.json", "analysis/dl_keybits_flip_r5.json",
        "analysis/dl_keybits_walsh_r5.json"]
APPEND = ["analysis/dl_check.jsonl", "analysis/neural_perkey.jsonl", "analysis/ntest_validate.jsonl",
          "analysis/prepend_eval.jsonl", "analysis/classical_baselines.jsonl"]


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in SKIP:
                yield from leaves(v, f"{p}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{p}[{i}]")
    else:
        yield p, x


def cmp(a, b):
    la, lb = dict(leaves(a)), dict(leaves(b))
    keys = sorted(set(la) | set(lb)); n_num = n_eq = 0; mabs = mrel = 0.0; worst = []; other = []
    for k in keys:
        x, y = la.get(k, "<missing>"), lb.get(k, "<missing>")
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool) and not isinstance(y, bool):
            n_num += 1; d = abs(x - y)
            if x == y or (math.isnan(x) and math.isnan(y)):   # equal (including the same infinity), or NaN in both records
                n_eq += 1
            else:
                r = d / max(abs(x), abs(y)); worst.append((d, r, k, x, y))
                mabs = max(mabs, d); mrel = max(mrel, r)
        elif x != y:
            other.append((k, str(x)[:60], str(y)[:60]))
    worst.sort(key=lambda t: -t[1])
    return dict(numeric=n_num, numeric_equal=n_eq, max_abs=mabs, max_rel=mrel,
                largest_rel=[dict(path=k, original=x, repro=y) for _, _, k, x, y in worst[:5]],
                other_diff=len(other), other_examples=[dict(path=k, original=x, repro=y) for k, x, y in other[:5]])


def load(p):
    if p.endswith(".jsonl"):
        return [json.loads(l) for l in open(p, encoding="utf8")]
    return json.load(open(p, encoding="utf8"))


def sig(r):
    return tuple(sorted((k, v) for k, v in r.items() if k not in SKIP and isinstance(v, (str, int, bool)) and not isinstance(v, float)))


out = dict(worktree=W, worktree_commit=subprocess.run(["git", "-C", W, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(), files={})
for spec in JSON:
    f = spec.split(":")[0]; o, w = f, os.path.join(W, f)
    if not os.path.exists(w):
        out["files"][f] = dict(status="missing in worktree"); continue
    out["files"][f] = cmp(load(o), load(w))
for f in APPEND:
    o = load(f); n0 = int(subprocess.run(["git", "-C", W, "show", f"HEAD:{f}"], capture_output=True, text=True, encoding="utf8").stdout.count("\n"))
    new = load(os.path.join(W, f))[n0:]; used = set(); pairs = []
    for i, r in enumerate(new):
        j = next((j for j, q in enumerate(o) if j not in used and sig(q) == sig(r)), None)
        note = ""
        if j is None:   # originals written before a field was added (data_seed, cipher): match on the fields both records have
            sr = dict(sig(r))
            j = next((j for j, q in enumerate(o) if j not in used and (sq := dict(sig(q)))
                      and all(sr[k] == v for k, v in sq.items() if k in sr) and set(sq) <= set(sr)), None)
            if j is not None:
                note = "matched on shared fields; absent from the original: " + ", ".join(sorted(set(sr) - set(dict(sig(o[j])))))
        if j is None:
            pairs.append(dict(new_line=n0 + i + 1, original_line=None, status="no original with the same parameters")); continue
        used.add(j); pairs.append(dict(new_line=n0 + i + 1, original_line=j + 1, note=note, **cmp(o[j], r)))
    out["files"][f] = dict(pairs=pairs)
sp = {}
bo = os.path.join("results_baseline", "results.jsonl"); bw = os.path.join(W, "results_baseline", "results.jsonl")
if os.path.exists(bo) and os.path.exists(bw):
    O = [json.loads(l) for l in open(bo)]; N = [json.loads(l) for l in open(bw)][len(O):]
    for r in N:
        q = [x for x in O if x.get("rounds") == r["rounds"]]
        sp[r["rounds"]] = dict(repro_acc=r["test"]["acc"], original_acc=[x["test"]["acc"] for x in q])
out["speck"] = sp
json.dump(out, open("analysis/repro_queue25.json", "w"), indent=1)
L = ["# Reproduction of the queue_25 records at a clean commit", "", f"Worktree commit {out['worktree_commit']}.", "",
     "| file | lines | numeric leaves | exactly equal | max abs diff | max rel diff | other differing leaves |", "|---|---|---|---|---|---|---|"]
for f, d in out["files"].items():
    for row in (d.get("pairs") or [d]):
        if "numeric" in row:
            L.append(f"| {f} | {row.get('original_line', '')}→{row.get('new_line', '')} | {row['numeric']} | {row['numeric_equal']} | {row['max_abs']:.3g} | {row['max_rel']:.3g} | {row['other_diff']}"
                     + (f" ({row['note']})" if row.get('note') else "") + " |")
        else:
            L.append(f"| {f} | {row.get('new_line', '')} | {row.get('status')} | | | | |")
for k, v in sp.items():
    L.append(f"| Speck32/64 {k} rounds, test accuracy | | original {v['original_acc']} | repro {v['repro_acc']} | | | |")
open("analysis/repro_queue25.md", "w", encoding="utf8").write("\n".join(L) + "\n")
print("\n".join(L))

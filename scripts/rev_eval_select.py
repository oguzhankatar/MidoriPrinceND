"""Evaluation jobs for the second-phase networks (queue_26a/26b_second_phase_training.sh), fixed before their evaluation
(2026-12-09). Prints one pending job per line: "<name> <module> <args...>", for scripts/queue_28_second_phase_evaluations.sh.

Second-phase runs: records of results_v2/results.jsonl started on or after 2026-12-08 with git_dirty false and a second-phase
tag (yan_delta_confirm, liu_delta_diff, ckpt_main_rerun, grid_*) or a PRINCE run with tag symmetric / asym_2_1 and
seed >= 3. Success rule of the study (scripts/make_ledger.py): own-test mean-logit difference z > 3.
Jobs for successful runs (same protocols as for the original networks):
  emp      scripts.empirical_n neural:<id> <rounds> <delta> emp T Nmin Nmax
           Midori64 4 rounds: 20000 1 24; 5 rounds Delta_A: 4000 256 32768; 5 rounds Delta_DL: 4000 64 16384;
           5 rounds Delta_L (new, no earlier network learned): 4000 256 65536;
           PRINCE 4 S-layers: 4000 16 2048; 5 S-layers: 1000 32768 2097152 (as for col4)
  perkey6  five-round Midori64 Delta_A networks of a configuration not evaluated behind the six-round prefix before
           (tags grid_pairdiff, grid_lowlr40): scripts.empirical_n neural:<id> 6 <Delta_6> perkey 32 24
  ckpt     runs with saved epochs (results_v2/epochs): scripts.neural_rev ckpt <id> 2000 Nmin Nmax (grid as for emp)
A job is pending when its record is not yet in analysis/empirical_n.jsonl (statistic, rounds, mode) or
analysis/neural_rev.jsonl (mode ckpt, run_id).
Usage: python -m scripts.rev_eval_select [--summary]"""
import sys, json, os, math
import numpy as np

REV_TAGS = {"yan_delta_confirm", "liu_delta_diff", "ckpt_main_rerun", "grid_depth1", "grid_pairdiff", "grid_diff",
            "grid_stream40", "grid_lowlr40"}
D6 = "0050000500000500"


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf8")] if os.path.exists(p) else []


def is_rev(r):
    if r["started_utc"] < "2026-12-08" or r.get("git_dirty"):
        return False
    return r["tag"] in REV_TAGS or (r["cipher"] == "prince" and r["tag"] in ("symmetric", "asym_2_1") and r["seed"] >= 3)


def z_test(r):
    d = np.load(f"results_v2/scores/{r['run_id']}.npz")
    z, y = d["test_logits"].astype(np.float64), d["test_labels"]
    z1, z0 = z[y == 1], z[y == 0]
    se = math.sqrt(z1.var() / len(z1) + z0.var() / len(z0))
    return (z1.mean() - z0.mean()) / se if se > 0 else 0.0


def d64(r):
    hi, lo = (int(x, 16) for x in r["delta"].split(","))
    return (hi << 32) | lo


def grid(r):
    c, rr, d = r["cipher"], r["rounds"], d64(r)
    if c == "midori64" and rr == 4:
        return 20000, 1, 24
    if c == "midori64" and rr == 5:
        return {0xa: (4000, 256, 32768), 0x000a00000a00a000: (4000, 64, 16384), 0x2: (4000, 256, 65536)}[d]
    if c == "prince" and rr == 4:
        return 4000, 16, 2048
    if c == "prince" and rr == 5:
        return 1000, 32768, 2097152
    raise KeyError((c, rr, hex(d)))


def main():
    # job lines are read by bash (queue_31 evalpass): no CR, or a last argument "cipher=prince<CR>" is not recognised
    sys.stdout.reconfigure(newline="\n")
    runs = [r for r in jl("results_v2/results.jsonl") if is_rev(r)]
    emp = {(e["statistic"], e["rounds"], e["mode"]) for e in jl("analysis/empirical_n.jsonl")}
    ck = {e["run_id"] for e in jl("analysis/neural_rev.jsonl") if e.get("mode") == "ckpt"}
    jobs, summ = [], []
    for r in runs:
        rid = r["run_id"]; z = z_test(r); ok = z > 3
        summ.append(f"{rid} {r['tag']} {r['cipher']} r{r['rounds']} {r['rep']} s{r['seed']} z={z:.1f} {'learned' if ok else 'not learned'}")
        if not ok:
            continue
        T, a, b = grid(r); pf = " cipher=prince" if r["cipher"] == "prince" else ""
        # PRINCE emp jobs are named rev_empP_<id>: the rev_emp_<id> runs of evalpass 2 used Midori64 pairs (CRLF) and stay DONE
        st = f"neural:{rid}"
        if (st, r["rounds"], "emp") not in emp:
            jobs.append(f"rev_emp{'P' if pf else ''}_{rid} scripts.empirical_n {st} {r['rounds']} {d64(r):016x} emp {T} {a} {b}{pf}")
        if r["cipher"] == "midori64" and r["rounds"] == 5 and d64(r) == 0xa and r["tag"] in ("grid_pairdiff", "grid_lowlr40") \
                and (st, 6, "perkey") not in emp:
            jobs.append(f"rev_perkey6_{rid} scripts.empirical_n {st} 6 {D6} perkey 32 24")
        if os.path.exists(f"results_v2/epochs/{rid}_ep0.pt") and rid not in ck:
            jobs.append(f"rev_ckpt_{rid} scripts.neural_rev ckpt {rid} 2000 {a} {b}{pf}")
    print("\n".join(summ if "--summary" in sys.argv else jobs))


if __name__ == "__main__":
    main()

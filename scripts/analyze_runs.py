"""Summarise provenance-tracked runs (records with run_id) per configuration.
Usage: python -m scripts.analyze_runs <results.jsonl> [more.jsonl ...] > analysis/summary.md
Per run   : test-sampling uncertainty (Wilson CI for accuracy, DeLong CI for AUC) on its own test set and on the shared
            common test set.
Per config: between-run uncertainty across independent seeds (mean, SD, t-based 95% CI), one-sided t-test of
            mean accuracy > 0.5. Runs with git_dirty=True are listed but excluded from the per-config summary."""
import sys, json, collections, math
from scipy import stats as st
from nd.stats import seed_summary

rows = []
for f in sys.argv[1:]:
    for i, l in enumerate(open(f), 1):
        r = json.loads(l)
        if "run_id" in r:
            r["_src"] = f"{f}#L{i}"; rows.append(r)

key = lambda r: (r["cipher"], r["rounds"], r["delta"], r["rep"], r["n_train"], r["epochs"], r["depth"], r.get("tag", ""))
groups = collections.defaultdict(list)
for r in rows: groups[key(r)].append(r)

print("# Run summary\n")
for k, rs in sorted(groups.items()):
    print(f"## {k[0]} r={k[1]} delta={k[2]} rep={k[3]} n_train={k[4]} epochs={k[5]} depth={k[6]} tag={k[7] or '-'}\n")
    print("| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rs, key=lambda r: r["seed"]):
        t, c = r["test_full"], r["common_test_full"]
        print(f"| {r['run_id']} | {r['seed']} | {r['git_commit'][:8] if r['git_commit'] else '?'} | {r['git_dirty']} | "
              f"{t['acc']:.4f} [{t['acc_wilson95'][0]:.4f}, {t['acc_wilson95'][1]:.4f}] | "
              f"{t['auc']:.4f} [{t['auc_delong95'][0]:.4f}, {t['auc_delong95'][1]:.4f}] | {c['acc']:.4f} | {c['auc']:.4f} | {r['_src']} |")
    clean = [r for r in rs if not r["git_dirty"]]
    seeds = sorted({r["seed"] for r in clean})
    if len(seeds) != len(clean):
        print("\n*Duplicate seeds among clean runs; between-run summary uses all clean runs.*")
    print()
    for label, getter in [("own-test accuracy", lambda r: r["test_full"]["acc"]),
                          ("own-test AUC", lambda r: r["test_full"]["auc"]),
                          ("common-test accuracy", lambda r: r["common_test_full"]["acc"]),
                          ("common-test AUC", lambda r: r["common_test_full"]["auc"])]:
        s = seed_summary([getter(r) for r in clean])
        if s["n"] >= 2:
            print(f"- **{label}** across {s['n']} clean runs: mean {s['mean']:.4f}, SD {s['sd']:.4f}, "
                  f"t-95% CI [{s['ci'][0]:.4f}, {s['ci'][1]:.4f}], range [{s['min']:.4f}, {s['max']:.4f}]")
        else:
            print(f"- **{label}**: {s['n']} clean run(s); between-run uncertainty not estimable")
    accs = [r["test_full"]["acc"] for r in clean]
    if len(accs) >= 2:
        tt = st.ttest_1samp(accs, 0.5, alternative="greater")
        print(f"- one-sided t-test, mean own-test accuracy > 0.5: t = {tt.statistic:.2f}, p = {tt.pvalue:.2e} (df = {len(accs)-1})")
    print()

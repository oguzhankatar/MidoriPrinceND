"""Checks for nd.stats against brute-force definitions. Run: python -I tests/test_stats.py <project_root>"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve()))
import numpy as np
from nd.stats import auc_delong, wilson_ci, seed_summary

rng = np.random.default_rng(1)
y = rng.integers(0, 2, 600).astype(bool)
s = rng.normal(size=600) + 0.4 * y
s[:50] = np.round(s[:50], 1)  # introduce ties
# brute-force AUC (Mann-Whitney with ties counted 1/2)
pos, neg = s[y], s[~y]
bf = ((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg))
d = auc_delong(s, y)
# brute-force DeLong variance from structural components
v10 = ((pos[:, None] > neg[None, :]) + 0.5 * (pos[:, None] == neg[None, :])).mean(axis=1)
v01 = ((pos[:, None] > neg[None, :]) + 0.5 * (pos[:, None] == neg[None, :])).mean(axis=0)
se_bf = np.sqrt(v10.var(ddof=1) / len(pos) + v01.var(ddof=1) / len(neg))
ok1 = abs(d["auc"] - bf) < 1e-12 and abs(d["se"] - se_bf) < 1e-12
lo, hi = wilson_ci(510616, 1_000_000)
ok2 = lo < 0.510616 < hi and abs((hi - lo) / 2 - 0.00098) < 2e-5
ss = seed_summary([0.5, 0.51, 0.52]); ok3 = abs(ss["mean"] - 0.51) < 1e-12 and abs(ss["sd"] - 0.01) < 1e-12
print(f"AUC {d['auc']:.6f} vs brute {bf:.6f}; SE {d['se']:.6f} vs brute {se_bf:.6f} -> {'OK' if ok1 else 'FAIL'}")
print(f"Wilson [{lo:.6f}, {hi:.6f}] -> {'OK' if ok2 else 'FAIL'}; seed_summary -> {'OK' if ok3 else 'FAIL'}")
sys.exit(0 if (ok1 and ok2 and ok3) else 1)

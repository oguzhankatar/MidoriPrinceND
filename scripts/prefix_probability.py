"""Measure the probability that one full Midori64 round maps Delta6 (0x5 in s2, s7, s13) to dA (0xa in s15).
Usage: python -m scripts.prefix_probability <log2_n> -> analysis/prefix_probability.json"""
import sys, json, math, subprocess
import numpy as np
from nd.midori import sub_cell, shuffle_cell, mix_column
lg = int(sys.argv[1]); n = 1 << lg; d6 = np.uint64(0x0050000500000500); target = np.uint64(0xa)
rng = np.random.default_rng(20261129); full = np.iinfo(np.uint64).max; hits = 0
f = lambda x: mix_column(shuffle_cell(sub_cell(x)))   # key and constant additions do not change differences
for _ in range(max(1, n >> 22)):
    p = rng.integers(0, full, min(n, 1 << 22), dtype=np.uint64, endpoint=True)
    hits += int(((f(p) ^ f(p ^ d6)) == target).sum())
pr = hits / n; se = math.sqrt(pr * (1 - pr) / n)
commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
out = dict(n=n, hits=hits, p=pr, se=se, log2_p=math.log2(pr), expected=2 ** -6, seed=20261129, git_commit=commit)
print(json.dumps(out)); json.dump(out, open("analysis/prefix_probability.json", "w"), indent=1)

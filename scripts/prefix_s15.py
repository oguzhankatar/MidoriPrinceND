"""Exact probability that the one-round prefix of the six-round distinguisher (input difference Delta_6) gives an
output difference with a single active cell in s15 (any value), and the probability of Delta_A itself (0xa in s15).
The difference after SubCell depends only on the S-box difference table (inputs uniform for any key), and ShuffleCell
and MixColumn are linear, so enumerating the output differences of the active S-boxes gives the exact values.
Pairs with a single active cell in s15 after the first round reach the same set of activity patterns as Delta_A in the
remaining five rounds (the pattern argument of scripts/zero_cols.py does not depend on the cell value), so they avoid
the impossible column values as well.
Usage: python -m scripts.prefix_s15 -> analysis/prefix_s15.json"""
import json, itertools, subprocess
from fractions import Fraction
import numpy as np
from nd import midori as M

D6 = 0x0050000500000500
SB = [int(v) for v in M.SB]
DDT = [[sum(1 for x in range(16) if SB[x] ^ SB[x ^ a] == b) for b in range(16)] for a in range(16)]
act = [j for j in range(16) if (D6 >> (60 - 4 * j)) & 15]
p_single, p_a = Fraction(0), Fraction(0)
for outs in itertools.product(range(1, 16), repeat=len(act)):
    pr = Fraction(1)
    for j, o in zip(act, outs):
        pr *= Fraction(DDT[(D6 >> (60 - 4 * j)) & 15][o], 16)
    if pr == 0:
        continue
    x = np.uint64(sum(o << (60 - 4 * j) for j, o in zip(act, outs)))
    y = int(M.mix_column(M.shuffle_cell(np.array([x], dtype=np.uint64)))[0])
    if y != 0 and y & ~0xF == 0:
        p_single += pr
        if y == 0xa:
            p_a += pr
rec = dict(delta6=hex(D6), p_single_s15=str(p_single), p_single_s15_float=float(p_single), p_delta_a=str(p_a),
           p_delta_a_float=float(p_a),
           git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
json.dump(rec, open("analysis/prefix_s15.json", "w"), indent=1)
print(rec)

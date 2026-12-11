"""Candidates for staged 6-round training of Midori64 (Gohr-style: prepend one round to a 5-round distinguisher).
A single active cell j with input difference d becomes, after SubCell (d -> d' with DDT probability p), ShuffleCell
(cell j moves to position dst with SHUF[dst] = j) and MixColumn, three active cells with equal difference d' in column
dst//4 (all rows except dst%4). Key addition does not change differences. So
   Delta6 = d at cell j  ->  Delta5 = d' at the 3 cells {4*(dst//4)+i : i != dst%4}   with probability p = DDT[d][d']/16.
We rank every Delta5 of this form (4 columns x 4 missing rows x 15 values) by the Bellini bias score at 4 and 5 rounds
and record, for each, the best prefix (j, d) and its probability. Output: probes/staged_candidates.jsonl"""
import json, numpy as np
from nd.midori import SB, SHUF
from scripts.bias_score import bias

S = [int(x) for x in SB]
DDT = np.zeros((16, 16), int)
for x in range(16):
    for d in range(16): DDT[d][S[x] ^ S[x ^ d]] += 1
put = lambda v, j: v << (60 - 4 * j)

rng = np.random.default_rng(2026); out = []
for col in range(4):
    for i0 in range(4):
        dst = 4 * col + i0; j = SHUF[dst]
        for dp in range(1, 16):
            d5 = sum(put(dp, 4 * col + i) for i in range(4) if i != i0)
            d = int(np.argmax(DDT[:, dp])); p = DDT[d][dp] / 16
            sc = {r: bias("midori64", d5, r, 1 << 16, rng) for r in (4, 5)}
            out.append(dict(delta5=f"0x{d5 >> 32:08x},0x{d5 & 0xffffffff:08x}", delta6=f"0x{put(d, j) >> 32:08x},0x{put(d, j) & 0xffffffff:08x}",
                            prefix_cell=j, d=d, d_prime=dp, p=p, bias4=sc[4], bias5=sc[5]))
ref = dict(delta5="0x00000000,0x0000000a (single cell, current 5-round)", bias4=bias("midori64", 0xa, 4, 1 << 16, rng),
           bias5=bias("midori64", 0xa, 5, 1 << 16, rng))
noise = bias("midori64", 0xa, 12, 1 << 16, rng)
with open("probes/staged_candidates.jsonl", "w") as f:
    for o in out: f.write(json.dumps(o) + "\n")
top = sorted(out, key=lambda o: -o["bias4"])[:10]
print("reference", ref, "noise floor (12 rounds)", noise)
for o in top: print(o)

"""Does a single round-key cell change the five-round DL bias of Yan et al. under independent round keys? (GPU)

As scripts/dl_localize.py, but for any target round key (WK, RK0..RK3) and any cell: every round key is drawn
independently and uniformly per pair, the given cell of the target key is fixed to x, and eps(x) is measured for all 16
values (used for RK_3[s9], the cell that meets the mask cell s9 before the final S-box).
Usage: python -m scripts.dl_localize_cell <target> <cell> <log2_pairs_per_value> -> analysis/dl_localize_cell_r5.jsonl"""
import sys, json, math, time, zlib, subprocess
import torch
from nd.midori_torch import _nibbles
from scripts.dl_check import YAN
from scripts.dl_localize import eps, dev

if __name__ == "__main__":
    target, cell, lg = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); n = 1 << lg
    d, o = YAN[5]
    din = torch.tensor(_nibbles(d), device=dev); mask = torch.tensor(_nibbles(o), device=dev)
    gen = torch.Generator(device=dev); gen.manual_seed(zlib.crc32(f"dl_localize_cell|{target}|{cell}|{lg}".encode())); t0 = time.time()
    e = [eps(n, gen, din, mask, target, x, cell=cell) for x in range(16)]
    mean = sum(e) / 16; se = 0.5 / math.sqrt(n); chi2 = sum(((v - mean) / se) ** 2 for v in e)
    rec = dict(rounds=5, target=target, cell=cell, pairs_per_value=n, se=se, eps=e, mean=mean, chi2_15df=chi2,
               seconds=round(time.time() - t0, 1),
               git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    print(json.dumps(rec)); open("analysis/dl_localize_cell_r5.jsonl", "a").write(json.dumps(rec) + "\n")

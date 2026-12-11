"""Quick probes for round range and input-difference search (small data, few epochs).
Usage:
  python -m scripts.probe rounds  <cipher> <delta> <r_min> <r_max>
  python -m scripts.probe delta   <cipher> <rounds>            # all single-nibble differences
Writes JSONL to probes/<mode>_<cipher>.jsonl"""
import sys, json, time, pathlib
import numpy as np, torch, torch.nn as nn
from nd.ciphers import CIPHERS
from nd.data import make_dataset
from nd.model import GohrNet
from nd.train import evaluate, cyclic_lr

DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def quick(c, r, delta, n_tr=200_000, n_te=100_000, ep=4, seed=0):
    torch.manual_seed(seed)
    Xtr, ytr = make_dataset(c, n_tr, r, delta, seed=1000 + seed)
    Xte, yte = make_dataset(c, n_te, r, delta, seed=2000 + seed)
    m = GohrNet(num_words=2 * c.BLOCK_WORDS, word_bits=c.WORD, depth=5).to(DEV)
    opt = torch.optim.Adam(m.parameters(), lr=2e-3, weight_decay=1e-5); lf = nn.BCEWithLogitsLoss()
    X = torch.from_numpy(Xtr).to(DEV); y = torch.from_numpy(ytr).to(DEV).float()
    for e in range(ep):
        for g in opt.param_groups: g["lr"] = cyclic_lr(e, n_cycle=ep)
        m.train(); perm = torch.randperm(len(X), device=DEV)
        for i in range(0, len(perm), 2000):
            idx = perm[i:i + 2000]; loss = lf(m(X[idx].float()), y[idx])
            opt.zero_grad(); loss.backward(); opt.step()
    return evaluate(m, Xte, yte, DEV)


def nibble_delta(pos, val, c):
    # pos 0 = most significant nibble of the 64-bit block; returns per-word tuple
    v = val << (60 - 4 * pos)
    return ((v >> 32) & 0xFFFFFFFF, v & 0xFFFFFFFF)


if __name__ == "__main__":
    mode, cname = sys.argv[1], sys.argv[2]; c = CIPHERS[cname]
    out = pathlib.Path("probes"); out.mkdir(exist_ok=True)
    f = open(out / f"{mode}_{cname}.jsonl", "a")
    if mode == "rounds":
        delta = tuple(int(d, 16) for d in sys.argv[3].split(","))
        for r in range(int(sys.argv[4]), int(sys.argv[5]) + 1):
            t = time.time(); res = quick(c, r, delta)
            rec = dict(cipher=cname, rounds=r, delta=sys.argv[3], **res, sec=round(time.time() - t, 1))
            print(json.dumps(rec), flush=True); f.write(json.dumps(rec) + "\n")
    else:
        r = int(sys.argv[3])
        for pos in range(16):
            for val in [0x1, 0x2, 0x4, 0x8]:
                d = nibble_delta(pos, val, c); t = time.time(); res = quick(c, r, d, ep=3)
                rec = dict(cipher=cname, rounds=r, pos=pos, val=val, delta=f"{d[0]:08x},{d[1]:08x}", **res, sec=round(time.time() - t, 1))
                print(json.dumps(rec), flush=True); f.write(json.dumps(rec) + "\n")

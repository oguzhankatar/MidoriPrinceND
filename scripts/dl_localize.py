"""Where does K0[s11] act on the five-round DL bias of Yan et al.? (GPU)

The key schedule of Midori64 uses K0 in the whitening key WK = K0 xor K1 and in the round keys RK_0 and RK_2 (rounds 1
and 3 of the five-round version; RK_i = K_(i mod 2) xor alpha_i). Here every round key (WK, RK_0..RK_3) is drawn
independently and uniformly per pair, and cell s11 of ONE of them is fixed to a value x; eps(x) is measured for all 16
values. If the bias depends on that round key cell alone, eps(x) varies with x as in the real key schedule.
Mode "pair": the cells s11 of RK_0 and RK_2 are both random, but their XOR is fixed to x.
Usage: python -m scripts.dl_localize <log2_pairs_per_value> -> analysis/dl_localize_r5.json"""
import sys, json, math, time, zlib, subprocess
import torch
from nd.midori_torch import MidoriTorch, _nibbles
from scripts.dl_check import YAN

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); mt = MidoriTorch(dev)
CH = 1 << 22
PAR = torch.tensor([bin(v).count("1") & 1 for v in range(16)], device=dev)


def enc(p, wk, rks):
    s = p ^ wk
    for i, rk in enumerate(rks):
        s = mt.sb[s][:, mt.shuf]
        v = s.view(-1, 4, 4); s = (v ^ v[:, :, 0:1] ^ v[:, :, 1:2] ^ v[:, :, 2:3] ^ v[:, :, 3:4]).reshape(-1, 16)
        s = s ^ rk
    return mt.sb[s] ^ wk


def eps(n, gen, din, mask, target, x, cell=11):
    z = 0; m = max(1, n // CH)
    for _ in range(m):
        ri = lambda: torch.randint(0, 16, (CH, 16), device=dev, generator=gen)
        wk, rks = ri(), [ri() for _ in range(4)]
        if target == "WK":
            wk[:, cell] = x
        elif target == "RK0^RK2":
            rks[2][:, cell] = rks[0][:, cell] ^ x
        else:
            rks[int(target[2])][:, cell] = x
        p = ri()
        dc = enc(p, wk, rks) ^ enc(p ^ din, wk, rks)
        z += int((PAR[dc & mask].sum(1) % 2 == 0).sum())
    return z / (m * CH) - 0.5


if __name__ == "__main__":
    lg = int(sys.argv[1]); n = 1 << lg
    d, o = YAN[5]
    din = torch.tensor(_nibbles(d), device=dev); mask = torch.tensor(_nibbles(o), device=dev)
    gen = torch.Generator(device=dev); gen.manual_seed(zlib.crc32(f"dl_localize|{lg}".encode())); t0 = time.time()
    out = {}
    for target in ("WK", "RK0", "RK1", "RK2", "RK3", "RK0^RK2"):
        e = [eps(n, gen, din, mask, target, x) for x in range(16)]
        mean = sum(e) / 16; se = 0.5 / math.sqrt(n)
        chi2 = sum(((v - mean) / se) ** 2 for v in e)
        out[target] = dict(eps=e, mean=mean, chi2_15df=chi2)
        print(target, round(mean * 1e3, 3), round(chi2, 1), [round(v * 1e3, 2) for v in e], round(time.time() - t0), flush=True)
    rec = dict(rounds=5, cell=11, pairs_per_value=n, se=0.5 / math.sqrt(n), targets=out, seconds=round(time.time() - t0, 1),
               git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    json.dump(rec, open("analysis/dl_localize_r5.json", "w"), indent=1)

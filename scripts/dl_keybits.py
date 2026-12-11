"""Which key bits determine the bias of Yan et al.'s Midori64 DL distinguisher? (GPU)

Stage "flip": for B random base keys, measure eps(K) and eps(K xor e_b) for each of the 128 key bits b
              (2^lg pairs each); report per bit the mean |change| and how often the change exceeds 6 SE.
Stage "walsh": for a given set S of key-bit indices (|S| <= 16), measure eps for every assignment of the bits in S, with
              the other key bits drawn at random per pair (so they are averaged out), and compute the Walsh spectrum
              eps(x) = sum_u w_u (-1)^{<u,x>}; report the significant coefficients.
Stage "nibflip": nibble-level screening (for six rounds, where bit-level flips are too costly): for B base keys and each
              of the 32 key nibbles (0..15 = K0 cells s0..s15, 16..31 = K1 cells), XOR the nibble with a random non-zero
              value and measure the change of eps (2^lg pairs per measurement).
Stage "nibvals": eps for each of the 16 values of one key nibble, all other key nibbles random per pair.
Key bits are numbered 0..127: 0..63 = K0 (bit 0 = most significant bit of K0), 64..127 = K1.
Usage: python -m scripts.dl_keybits nibflip <rounds> <B> <log2_pairs>
       python -m scripts.dl_keybits nibvals <rounds> <log2_pairs> <nibble index 0..31>
       python -m scripts.dl_keybits flip <rounds> <B> <log2_pairs>
       python -m scripts.dl_keybits walsh <rounds> <log2_pairs> <b1,b2,...>
Output: analysis/dl_keybits_<stage>_r<rounds>.json"""
import sys, json, math, time, zlib
import numpy as np, torch
from nd.midori_torch import MidoriTorch, _nibbles
from scripts.dl_check import YAN

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); mt = MidoriTorch(dev)
CH = 1 << 22
PAR = torch.tensor([bin(v).count("1") & 1 for v in range(16)], device=dev)


def key_nibbles(bits):
    """bits: (128,) 0/1 tensor -> (k0, k1) nibble tensors (1,16)."""
    b = bits.view(32, 4)
    nib = (b * torch.tensor([8, 4, 2, 1], device=dev)).sum(1)
    return nib[:16].view(1, 16), nib[16:].view(1, 16)


def eps_fixed(r, bits, n, gen, din, mask):
    k0, k1 = key_nibbles(bits); z = 0
    for _ in range(max(1, n // CH)):
        p = torch.randint(0, 16, (CH, 16), device=dev, generator=gen)
        dc = mt.encrypt(p, k0.expand(CH, 16), k1.expand(CH, 16), r) ^ mt.encrypt(p ^ din, k0.expand(CH, 16), k1.expand(CH, 16), r)
        z += int((PAR[dc & mask].sum(1) % 2 == 0).sum())
    return z / (max(1, n // CH) * CH) - 0.5


def eps_partial(r, S, x, n, gen, din, mask):
    """eps with the bits in S fixed to the assignment x and all other key bits random per pair."""
    z = 0
    for _ in range(max(1, n // CH)):
        bits = torch.randint(0, 2, (CH, 128), device=dev, generator=gen)
        for i, b in enumerate(S):
            bits[:, b] = (x >> (len(S) - 1 - i)) & 1
        nib = (bits.view(CH, 32, 4) * torch.tensor([8, 4, 2, 1], device=dev)).sum(2)
        k0, k1 = nib[:, :16], nib[:, 16:]
        p = torch.randint(0, 16, (CH, 16), device=dev, generator=gen)
        dc = mt.encrypt(p, k0, k1, r) ^ mt.encrypt(p ^ din, k0, k1, r)
        z += int((PAR[dc & mask].sum(1) % 2 == 0).sum())
    return z / (max(1, n // CH) * CH) - 0.5


def eps_nib(r, k0, k1, n, gen, din, mask, fix=None):
    """k0, k1: (1,16) nibble keys (fix=None) or None; fix=(j, x): nibble j fixed to x, others random per pair."""
    z = 0; m = max(1, n // CH)
    for _ in range(m):
        if fix is None:
            a, b = k0.expand(CH, 16), k1.expand(CH, 16)
        else:
            kk = torch.randint(0, 16, (CH, 32), device=dev, generator=gen); kk[:, fix[0]] = fix[1]
            a, b = kk[:, :16], kk[:, 16:]
        p = torch.randint(0, 16, (CH, 16), device=dev, generator=gen)
        dc = mt.encrypt(p, a, b, r) ^ mt.encrypt(p ^ din, a, b, r)
        z += int((PAR[dc & mask].sum(1) % 2 == 0).sum())
    return z / (m * CH) - 0.5


if __name__ == "__main__":
    stage, r = sys.argv[1], int(sys.argv[2])
    d, o = YAN[r]
    din = torch.tensor(_nibbles(d), device=dev); mask = torch.tensor(_nibbles(o), device=dev)
    gen = torch.Generator(device=dev); gen.manual_seed(zlib.crc32(" ".join(sys.argv[1:]).encode())); t0 = time.time()
    if stage == "nibflip":
        B, lg = int(sys.argv[3]), int(sys.argv[4]); n = 1 << lg; se = 0.5 / math.sqrt(n)
        delta = np.zeros((B, 32)); base = []
        for bidx in range(B):
            kk = torch.randint(0, 16, (1, 32), device=dev, generator=gen)
            e0 = eps_nib(r, kk[:, :16], kk[:, 16:], n, gen, din, mask); base.append(e0)
            for j in range(32):
                k2 = kk.clone(); k2[0, j] ^= int(torch.randint(1, 16, (1,), device=dev, generator=gen))
                delta[bidx, j] = eps_nib(r, k2[:, :16], k2[:, 16:], n, gen, din, mask) - e0
            print(bidx, e0, np.round(np.abs(delta[bidx]) / (se * math.sqrt(2)), 1).tolist(), round(time.time() - t0), flush=True)
        zz = np.abs(delta) / (se * math.sqrt(2))
        out = dict(stage="nibflip", rounds=r, B=B, pairs=n, se=se, base_eps=base, delta=delta.tolist(),
                   z_abs=zz.tolist(), max_z_per_nibble=zz.max(0).tolist(),
                   influential=[int(j) for j in np.where(zz.max(0) > 5)[0]])
    elif stage == "nibvals":
        lg, j = int(sys.argv[3]), int(sys.argv[4]); n = 1 << lg
        e = [eps_nib(r, None, None, n, gen, din, mask, fix=(j, x)) for x in range(16)]
        H = np.array([[(-1) ** bin(u & x).count("1") for x in range(16)] for u in range(16)])
        w = H @ np.array(e) / 16; se_w = 0.5 / math.sqrt(n) / 4
        out = dict(stage="nibvals", rounds=r, nibble=j, pairs=n, eps=e, se_eps=0.5 / math.sqrt(n), walsh=w.tolist(), se_walsh=se_w,
                   significant=[(int(u), float(w[u])) for u in np.argsort(-np.abs(w)) if abs(w[u]) > 6 * se_w])
        stage = f"nibvals{j}"
    elif stage == "flip":
        B, lg = int(sys.argv[3]), int(sys.argv[4]); n = 1 << lg; se = 0.5 / math.sqrt(n)
        delta = np.zeros((B, 128)); base = []
        for bidx in range(B):
            bits = torch.randint(0, 2, (128,), device=dev, generator=gen)
            e0 = eps_fixed(r, bits, n, gen, din, mask); base.append(e0)
            for b in range(128):
                bb = bits.clone(); bb[b] ^= 1
                delta[bidx, b] = eps_fixed(r, bb, n, gen, din, mask) - e0
            print(bidx, round(e0, 5), int((np.abs(delta[bidx]) > 6 * se * math.sqrt(2)).sum()), round(time.time() - t0), flush=True)
        thr = 6 * se * math.sqrt(2)
        out = dict(stage="flip", rounds=r, B=B, pairs=n, se=se, base_eps=base,
                   mean_abs_delta=np.abs(delta).mean(0).tolist(), frac_significant=(np.abs(delta) > thr).mean(0).tolist(),
                   influential=[int(b) for b in np.where((np.abs(delta) > thr).mean(0) > 0)[0]])
    else:
        lg = int(sys.argv[3]); S = [int(x) for x in sys.argv[4].split(",")]; n = 1 << lg; k = len(S)
        e = np.array([eps_partial(r, S, x, n, gen, din, mask) for x in range(1 << k)])
        H = np.array([[(-1) ** bin(u & x).count("1") for x in range(1 << k)] for u in range(1 << k)])
        w = H @ e / (1 << k); se_w = 0.5 / math.sqrt(n) / math.sqrt(1 << k)
        sig = [(int(u), float(w[u])) for u in np.argsort(-np.abs(w)) if abs(w[u]) > 6 * se_w]
        out = dict(stage="walsh", rounds=r, S=S, pairs=n, eps=e.tolist(), walsh=w.tolist(), se_walsh=se_w, significant=sig)
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(f"analysis/dl_keybits_{stage}_r{r}.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k in ("influential", "significant", "seconds", "base_eps")}))

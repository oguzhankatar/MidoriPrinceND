"""Midori64 on the GPU (PyTorch), state as 16 nibbles s0..s15 (s0 = most significant), same definition as nd/midori.py.
Used only to generate fresh training data on the fly (nd/train_stream.py); equality with nd/midori.py is tested in
tests/test_midori_torch.py for all round numbers 1..16."""
import torch
from .midori import SB as _SB, SHUF as _SHUF, ALPHA as _ALPHA


def _nibbles(v):
    return [(int(v) >> (60 - 4 * j)) & 0xF for j in range(16)]


class MidoriTorch:
    def __init__(self, dev):
        self.dev = dev
        self.sb = torch.tensor([int(x) for x in _SB], dtype=torch.long, device=dev)
        self.shuf = torch.tensor(_SHUF, dtype=torch.long, device=dev)
        self.alpha = torch.tensor([_nibbles(a) for a in _ALPHA], dtype=torch.long, device=dev)  # (15, 16)
        self.shifts = torch.tensor([3, 2, 1, 0], dtype=torch.long, device=dev)

    def encrypt(self, p, k0, k1, r):
        """p, k0, k1: (n, 16) long nibble tensors; r-1 full rounds + SubCell + WK (as nd.midori.encrypt_rounds)."""
        wk = k0 ^ k1; s = p ^ wk
        for i in range(r - 1):
            s = self.sb[s][:, self.shuf]
            v = s.view(-1, 4, 4); s = (v ^ v[:, :, 0:1] ^ v[:, :, 1:2] ^ v[:, :, 2:3] ^ v[:, :, 3:4]).reshape(-1, 16)
            s = s ^ (k0 if i % 2 == 0 else k1) ^ self.alpha[i]
        return self.sb[s] ^ wk

    def bits(self, nib):
        """(n,16) nibbles -> (n,64) bits, MSB first (identical to nd.data.to_bits on the two 32-bit words)."""
        return ((nib.unsqueeze(2) >> self.shifts) & 1).reshape(nib.shape[0], 64)

    def batch(self, n, r, delta_nib, rep, gen):
        """Fresh Gohr-style batch: label 1 = (P, P xor delta), label 0 = (P, random), random key per sample."""
        ri = lambda: torch.randint(0, 16, (n, 16), device=self.dev, generator=gen)
        y = torch.randint(0, 2, (n,), device=self.dev, generator=gen)
        k0, k1, p0, rnd = ri(), ri(), ri(), ri()
        p1 = torch.where(y.unsqueeze(1) == 1, p0 ^ delta_nib, rnd)
        c0, c1 = self.encrypt(p0, k0, k1, r), self.encrypt(p1, k0, k1, r)
        parts = {"pair": [c0, c1], "pair_diff": [c0, c1, c0 ^ c1], "diff": [c0 ^ c1]}[rep]
        return torch.cat([self.bits(c) for c in parts], 1).float(), y.float()


def delta_nibbles(delta_words, dev):
    hi, lo = delta_words; return torch.tensor(_nibbles((hi << 32) | lo), dtype=torch.long, device=dev)

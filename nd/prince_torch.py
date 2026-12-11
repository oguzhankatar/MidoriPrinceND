"""PRINCE on the GPU (PyTorch), state as 16 nibbles n0..n15 (n0 = most significant), same definition as nd/prince.py.
r = number of S-box layers (nf forward rounds + 2 middle layers + nb backward rounds, split as in Prince.split_rounds).
Equality with nd/prince.py is tested in tests/test_prince_torch.py."""
import torch
from . import prince as PR


def _nib(v):
    return [(int(v) >> (60 - 4 * j)) & 0xF for j in range(16)]


class PrinceTorch:
    def __init__(self, dev):
        self.dev = dev
        self.mp = torch.tensor(PR.MPRIME, dtype=torch.float32, device=dev)
        self.sb = torch.tensor([int(x) for x in PR.SBOX], dtype=torch.long, device=dev)
        self.sbi = torch.tensor([int(x) for x in PR.SBOX_INV], dtype=torch.long, device=dev)
        self.sr = torch.tensor(PR.SR, dtype=torch.long, device=dev)
        self.sri = torch.tensor([int(x) for x in PR.SR_INV], dtype=torch.long, device=dev)
        self.rc = [torch.tensor(_nib(v), dtype=torch.long, device=dev) for v in PR.RC]
        self.shifts = torch.tensor([3, 2, 1, 0], dtype=torch.long, device=dev)
        self.w = torch.tensor([8, 4, 2, 1], dtype=torch.long, device=dev)

    def bits(self, n):
        return ((n.unsqueeze(2) >> self.shifts) & 1).reshape(n.shape[0], 64)

    def frombits(self, b):
        return (b.reshape(-1, 16, 4) * self.w).sum(2)

    def mprime(self, n):
        return self.frombits((self.bits(n).float() @ self.mp.T).long() & 1)

    def k0prime(self, k0):
        b = self.bits(k0); bp = torch.roll(b, 1, 1); bp[:, 0] = b[:, 63]; bp[:, 63] ^= b[:, 0]
        return self.frombits(bp)

    def encrypt(self, p, k0, k1, r):
        nf, nb = PR.Prince.split_rounds(r)
        s = p ^ k0 ^ k1 ^ self.rc[0]
        for i in range(1, nf + 1):
            s = self.mprime(self.sb[s])[:, self.sr] ^ self.rc[i] ^ k1
        s = self.sbi[self.mprime(self.sb[s])]
        for i in range(11 - nb, 11):
            s = self.sbi[self.mprime((s ^ k1 ^ self.rc[i])[:, self.sri])]
        return s ^ self.rc[11] ^ k1 ^ self.k0prime(k0)

"""PrinceTorch equals the numpy reference nd/prince.py for all S-layer counts 2..12 (random inputs) and reproduces
the designer test vectors for the full cipher (r = 12). Also: the bit layout of PrinceTorch.bits equals that of the
training data (nd/data.py), and the fresh batches of nd/train_stream.py encrypt (P, P xor delta) for label 1."""
import numpy as np, torch
from nd import prince as PR
from nd.prince_torch import PrinceTorch, _nib

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); pt_ = PrinceTorch(dev)
T = lambda a: torch.tensor([_nib(int(x)) for x in a], dtype=torch.long, device=dev)


def test_equal_numpy():
    rng = np.random.default_rng(7)
    for r in range(2, 13):
        p, k0, k1 = (rng.integers(0, 2**64 - 1, 64, dtype=np.uint64, endpoint=True) for _ in range(3))
        nf, nb = PR.Prince.split_rounds(r)
        ref = PR.encrypt_rounds(p, k0, k1, nf, nb)
        assert bool((pt_.encrypt(T(p), T(k0), T(k1), r) == T(ref)).all()), r


def test_vectors():
    V = [(0x0000000000000000, 0x0000000000000000, 0x0000000000000000, 0x818665aa0d02dfda),
         (0xffffffffffffffff, 0x0000000000000000, 0x0000000000000000, 0x604ae6ca03c20ada),
         (0x0000000000000000, 0xffffffffffffffff, 0x0000000000000000, 0x9fb51935fc3df524),
         (0x0000000000000000, 0x0000000000000000, 0xffffffffffffffff, 0x78a54cbe737bb7ef),
         (0x0123456789abcdef, 0x0000000000000000, 0xfedcba9876543210, 0xae25ad3ca8fa9ccf)]
    for p, k0, k1, c in V:
        assert bool((pt_.encrypt(T([p]), T([k0]), T([k1]), 12) == T([c])).all())


def test_bits_layout_and_stream_batch():
    from nd.data import to_bits
    from nd.midori_torch import delta_nibbles
    from nd.train_stream import batch
    rng = np.random.default_rng(11)
    p, k0, k1 = (rng.integers(0, 2**64 - 1, 64, dtype=np.uint64, endpoint=True) for _ in range(3))
    for r in (4, 5, 6):
        nf, nb = PR.Prince.split_rounds(r)
        c = PR.encrypt_rounds(p, k0, k1, nf, nb)
        hi, lo = (c >> np.uint64(32)) & np.uint64(0xFFFFFFFF), c & np.uint64(0xFFFFFFFF)
        assert np.array_equal(pt_.bits(T(c)).cpu().numpy().astype(np.uint8), to_bits([hi, lo], 32)), r
    dn = delta_nibbles((0x00000001, 0x00000000), dev)
    assert dn.tolist() == _nib(0x0000000100000000)
    gen = torch.Generator(device=dev); gen.manual_seed(3)
    X, y = batch(pt_, 4096, 4, dn, "pair_diff", gen)
    c0 = X[:, :64].long(); c1 = X[:, 64:128].long(); d = X[:, 128:].long()
    assert bool(((c0 ^ c1) == d).all()) and 0.4 < float(y.mean()) < 0.6


if __name__ == "__main__":
    test_equal_numpy(); test_vectors(); test_bits_layout_and_stream_batch(); print("PrinceTorch: all tests passed")

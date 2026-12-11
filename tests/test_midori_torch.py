import numpy as np, torch
from nd.midori import encrypt_rounds
from nd.midori_torch import MidoriTorch, _nibbles
from nd.data import to_bits


def _to_nib(a): return torch.tensor([_nibbles(int(x)) for x in a], dtype=torch.long)


def test_torch_equals_numpy_all_rounds():
    rng = np.random.default_rng(5); full = np.iinfo(np.uint64).max
    p, k0, k1 = (rng.integers(0, full, 300, dtype=np.uint64, endpoint=True) for _ in range(3))
    mt = MidoriTorch(torch.device("cpu"))
    for r in range(1, 17):
        c_np = encrypt_rounds(p, k0, k1, r)
        c_t = mt.encrypt(_to_nib(p), _to_nib(k0), _to_nib(k1), r)
        assert torch.equal(c_t, _to_nib(c_np)), r
        hi, lo = (c_np >> np.uint64(32)) & np.uint64(0xFFFFFFFF), c_np & np.uint64(0xFFFFFFFF)
        assert np.array_equal(mt.bits(c_t).numpy().astype(np.uint8), to_bits([hi, lo], 32))


if __name__ == "__main__":
    test_torch_equals_numpy_all_rounds()
    print("MidoriTorch equals NumPy Midori64 for rounds 1..16: passed")

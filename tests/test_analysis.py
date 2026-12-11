"""Analysis-level checks: the N_emp fit, classical tables, the logistic combination, key-mixture N, the exact DL bias, the stored training records and weights, and the separation of the data sets of the pre-specified evaluation.
Runs on the CPU or a GPU (about 2-4 minutes on a CPU). Run from the archive root: python -m tests.test_analysis"""
import json, math, zlib, pathlib
from fractions import Fraction
import numpy as np, torch
from scipy.stats import norm

Z = norm.ppf(0.99)


def test_nemp_gaussian():
    """N_emp of sums of Gaussian per-pair statistics equals the closed form (2 z_0.99 / mu)^2 for unit variances."""
    import scripts.empirical_n as EN
    mu, T = 0.2, 4000
    true = (2 * Z / mu) ** 2                                  # 541
    grid = sorted({int(round(128 * 2 ** (j / 4))) for j in range(4 * 4 + 1)})
    rng = np.random.default_rng(3)
    R = np.cumsum(rng.normal(mu, 1, (T, grid[-1])), 1)[:, np.array(grid) - 1]
    Q = np.cumsum(rng.normal(0, 1, (T, grid[-1])), 1)[:, np.array(grid) - 1]
    n_hat = EN.nemp(R, Q, grid, False)[0]
    assert abs(math.log2(n_hat) - math.log2(true)) < 0.1, (n_hat, true)


def test_tables_and_llr_sign():
    """Smoothed column tables are normalised; the column LLR has positive mean on real and negative on random pairs."""
    import scripts.empirical_n as EN, scripts.classical_baselines as CB, scripts.classical_rev as CR
    from nd.midori_torch import _nibbles
    dev = EN.dev; EN.DELTA = torch.tensor(_nibbles(0xa), device=dev); CR.EST = "jeffreys"
    gen = torch.Generator(device=dev); gen.manual_seed(7)
    Tb = CR.tables(4, EN.DELTA, 1 << 16, gen)
    tot = (torch.exp(Tb["lq"]) / 65536).sum(1)
    assert torch.allclose(tot, torch.ones_like(tot), atol=1e-9), tot
    m = {real: float(CR.features(Tb, CB.pairs(1 << 16, 4, EN.DELTA, real, gen))[0].sum(1).mean()) for real in (True, False)}
    assert m[True] > 0 > m[False], m


def test_logistic_constant_feature():
    """The logistic combination stays finite when a feature is constant (zero standard deviation)."""
    import scripts.classical_rev as CR
    g = torch.Generator().manual_seed(1)
    X1 = torch.randn(2000, 3, generator=g, dtype=torch.float64) + 0.3
    X0 = torch.randn(2000, 3, generator=g, dtype=torch.float64)
    X1[:, 2] = 1.0; X0[:, 2] = 1.0
    w, _ = CR.fit_logistic(X1.to(CR.dev), X0.to(CR.dev))
    assert torch.isfinite(w).all() and float(w[0]) > 0 and float(w[1]) > 0, w


def test_mixture_single_key():
    """With one key class the key-mixture N reduces to the Gaussian closed form."""
    import scripts.mixture_n as MX
    m1, s1, m0, s0 = np.array([0.02]), np.array([1.0]), np.array([0.0]), np.array([1.0])
    lg = MX.root(m1, s1, m0, s0)
    assert abs(lg - math.log2((Z * 2 / 0.02) ** 2)) < 0.05, lg


def test_dl_exact_bias():
    """Exact five-round DL bias: five distinct values, negative iff k45 = k47, and agreement with 2^28-pair
    measurements per value of K0[s11] (independent GPU implementation; RK_0[s11] = K0[s11] xor 1)."""
    ex = json.load(open("analysis/dl_exact_r5.json"))
    eps = [Fraction(x) for x in ex["eps"]]                     # indexed by RK_0[s11]
    assert len(set(eps)) == 5
    assert all(e.denominator <= 2 ** 27 for e in eps)
    for v in range(16):                                         # v = K0[s11]; k45, k47 = bits 2 and 0 of v (MSB = k44)
        assert (eps[v ^ 1] < 0) == (((v >> 2) & 1) == (v & 1)), v
    me = json.load(open("analysis/dl_keybits_nibvals11_r5.json"))
    z = [(me["eps"][v] - float(eps[v ^ 1])) / me["se_eps"] for v in range(16)]
    assert max(abs(x) for x in z) < 4 and sum(x * x for x in z) < 40, z


def test_training_records():
    """Every successful run has a positive Platt slope; the stored weights match analysis/model_hashes.txt."""
    import csv, hashlib
    recs = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}
    ok = [r["run_id"] for r in csv.DictReader(open("analysis/run_ledger.csv")) if r["success_test"] == "1" and r["dir"] == "results_v2"]
    assert ok and all(recs[i]["test"]["platt"][0] > 0 for i in ok)
    for line in open("analysis/model_hashes.txt"):
        h, f = line.split()
        if pathlib.Path(f).is_file():
            assert hashlib.sha256(open(f, "rb").read()).hexdigest() == h, f


def test_weights_reproduce_logits():
    """The weights of the seed-0 network reproduce the first 20 000 stored test logits (test set regenerated from its seed;
    on the GPU of the runs exactly, on other devices up to rounding)."""
    from nd.ciphers import CIPHERS
    from nd.data import make_dataset, n_words
    from nd.model import GohrNet
    rid = "a66377279c9d"
    rec = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}[rid]
    c = CIPHERS[rec["cipher"]]; delta = tuple(int(d, 16) for d in rec["delta"].split(","))
    X, y = make_dataset(c, rec["n_test"], rec["rounds"], delta, seed=rec["seed"] * 3 + 2, rep=rec["rep"])
    m = GohrNet(num_words=n_words(c, rec["rep"]), word_bits=c.WORD, depth=rec["depth"])
    m.load_state_dict(torch.load(f"results_v2/{rid}.pt", map_location="cpu")); m.eval()
    with torch.no_grad():
        z = m(torch.from_numpy(X[:20000]).float()).view(-1).numpy()
    s = np.load(f"results_v2/{rec['scores_file']}")
    assert np.array_equal(s["test_labels"][:20000], y[:20000])
    d = np.abs(z - s["test_logits"][:20000])                  # CPU and GPU kernels differ in rounding only
    assert np.median(d) < 1e-4 and d.max() < 1e-2, (np.median(d), d.max())


def test_confirm_sets_disjoint():
    """The data sets A, B, C of the pre-specified evaluation use different generator seeds, and so do the table seeds."""
    for s in ("S1", "S2", "S3"):
        seeds = [zlib.crc32(f"confirm|{s}|{x}".encode()) for x in ("A", "B", "C", "boot")]
        assert len(set(seeds)) == 4
    names = ["col4_smooth_A", "col4_reg_A", "col4_reg_B", "combo5_smooth_A", "combo5_reg_A", "combo5_reg_B"]
    t = [zlib.crc32(f"confirm|tables|{s}|{n}".encode()) for s in ("S1", "S2", "S3") for n in names]
    assert len(set(t)) == len(t)


if __name__ == "__main__":
    fails = 0
    for name, f in list(globals().items()):
        if name.startswith("test_") and callable(f):
            try:
                f(); print("ok  ", name)
            except Exception as e:                              # report every test, then fail
                fails += 1; print("FAIL", name, repr(e)[:300])
    raise SystemExit(1 if fails else 0)

"""Column differences that never occur for real pairs (GPU count, exact activity-pattern argument for Midori64).

For an input difference Delta and r rounds, counts the 16-bit column values of D = C xor C' over 2^log2_n real pairs
(one fresh random key per pair, the generator of scripts/classical_baselines.py, so the same pairs as the tables) and
lists the values with count zero per column. A random pair (D uniform) hits one of them with probability
p = 1 - prod_c (1 - z_c / 2^16). The test "decide random if any of N pairs hits such a value" then never errs on
real pairs (if the values are impossible) and errs on random data with probability (1 - p)^N, so at alpha = beta = 1%
it needs N_veto = ln(100) / -ln(1 - p) pairs.

Midori64 only: an upper bound on the reachable activity patterns. SubCell, ShuffleCell and key addition map activity
patterns deterministically; for MixColumn the possible output patterns of each input column pattern are enumerated over
all 2^16 column differences. Propagating the set of patterns through the r - 1 full rounds (the last round has no
MixColumn) gives a superset of the reachable output patterns of D, for every key. A column pattern outside it is
impossible, and so is every column value with that pattern.

Mode "prefix" also counts how often six-round real pairs (Delta6, the one-round prefix) and random pairs hit the
values that are zero at five rounds with Delta_A.
Usage: python -m scripts.zero_cols <rounds> <delta64 hex> <log2_n> [prefix <delta6 hex> <log2_n6>] [cipher=prince]
-> analysis/zero_cols.jsonl"""
import sys, json, math, subprocess
import numpy as np, torch
import scripts.classical_baselines as CB
from nd.midori_torch import _nibbles
from nd.midori import SHUF

dev = CB.dev
ARGS = [a for a in sys.argv[1:] if a != "cipher=prince"]


def column_counts(r, dn, n, seed):
    gen = torch.Generator(device=dev); gen.manual_seed(seed)
    cnt = torch.zeros(4, 65536, dtype=torch.float64, device=dev)
    for m in CB.chunks(n):
        D = CB.pairs(m, r, dn, True, gen)
        for c in range(4):
            cnt[c] += torch.bincount(CB.col_index(D, c), minlength=65536).double()
    return cnt.cpu().numpy()


def hit_rate(r, dn, n, zero, real, seed):
    gen = torch.Generator(device=dev); gen.manual_seed(seed)
    z = torch.tensor(zero, device=dev)                     # (4, 65536) bool
    hits = 0
    for m in CB.chunks(n):
        D = CB.pairs(m, r, dn, real, gen)
        h = torch.zeros(m, dtype=torch.bool, device=dev)
        for c in range(4):
            h |= z[c][CB.col_index(D, c)]
        hits += int(h.sum())
    return hits / n


def mixcolumn_patterns():
    """T[p, q] = True if a column difference with activity pattern p (bit i = cell i of the column) can leave
    MixColumn (out_i = t xor a_i, t = xor of the column) with pattern q."""
    a = np.arange(65536)
    cells = [(a >> (12 - 4 * i)) & 15 for i in range(4)]           # cell i = i-th nibble from the top
    t = cells[0] ^ cells[1] ^ cells[2] ^ cells[3]
    pin = sum((cells[i] != 0).astype(int) << i for i in range(4))
    pout = sum(((t ^ cells[i]) != 0).astype(int) << i for i in range(4))
    T = np.zeros((16, 16), dtype=bool)
    T[pin, pout] = True
    return T


def reachable_patterns(delta_nibbles, full_rounds):
    """Superset of the reachable 16-cell activity patterns after `full_rounds` rounds (bit j = cell s_j)."""
    T = mixcolumn_patterns().astype(np.int64)
    idx = np.arange(65536)
    perm = sum(((idx >> SHUF[d]) & 1) << d for d in range(16))    # pattern after ShuffleCell (cell d <- cell SHUF[d])
    R = np.zeros(65536, dtype=bool)
    R[sum(int(v != 0) << j for j, v in enumerate(delta_nibbles))] = True
    for _ in range(full_rounds):
        S = np.zeros(65536, dtype=bool); S[perm[R]] = True
        X = S.reshape(16, 16, 16, 16)                              # axes: column 3, 2, 1, 0 (pattern bits 4c..4c+3)
        for ax in range(4):
            X = np.moveaxis((np.moveaxis(X, ax, -1).astype(np.int64) @ T) > 0, -1, ax)
        R = X.reshape(65536)
    return R


def impossible_values(R):
    """Per column: boolean (65536,) of column values (cell 4c = top nibble) whose activity pattern is unreachable."""
    X = R.reshape(16, 16, 16, 16)
    out = []
    v = np.arange(65536)
    vpat = sum((((v >> (12 - 4 * i)) & 15) != 0).astype(int) << i for i in range(4))
    for c in range(4):
        ax = 3 - c
        possible = np.moveaxis(X, ax, 0).reshape(16, -1).any(axis=1)
        out.append(~possible[vpat])
    return np.array(out)


def main():
    r, d64, lg = int(ARGS[0]), int(ARGS[1], 16), float(ARGS[2])
    dn = torch.tensor(_nibbles(d64), device=dev)
    n = int(round(2 ** lg))
    cnt = column_counts(r, dn, n, seed=20261211 + r)
    zero = cnt == 0
    z = [int(zero[c].sum()) for c in range(4)]
    p = 1 - float(np.prod([1 - zc / 65536 for zc in z]))
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "scripts/zero_cols.py", "scripts/classical_baselines.py",
                                 "nd/"], capture_output=True, text=True).stdout.strip())
    rec = dict(cipher=CB.CIPHER, rounds=r, delta=hex(d64), log2_n=lg, zeros_per_column=z,
               min_nonzero_count=[int(cnt[c][cnt[c] > 0].min()) for c in range(4)], expected_per_value=n / 65536,
               zero_values={c: [f"{v:04x}" for v in np.nonzero(zero[c])[0][:64]] for c in range(4)},
               p_hit_random=p, log2_N_veto=(math.log2(math.log(100) / -math.log1p(-p)) if p > 0 else None),
               git_commit=commit, git_dirty=dirty)
    if CB.CIPHER == "midori64":
        imp = impossible_values(reachable_patterns(_nibbles(d64), r - 1))
        rec.update(impossible_per_column=[int(imp[c].sum()) for c in range(4)],
                   zeros_equal_impossible=bool((imp == zero).all()), impossible_subset_of_zeros=bool((imp <= zero).all()))
    if len(ARGS) > 3 and ARGS[3] == "prefix":
        d6, lg6 = int(ARGS[4], 16), float(ARGS[5]); n6 = int(round(2 ** lg6))
        dn6 = torch.tensor(_nibbles(d6), device=dev)
        rec.update(prefix_delta6=hex(d6), log2_n6=lg6,
                   hit_real6=hit_rate(r + 1, dn6, n6, zero, True, seed=20261217),
                   hit_random6=hit_rate(r + 1, dn6, n6, zero, False, seed=20261218),
                   hit_real5_fresh=hit_rate(r, dn, n6, zero, True, seed=20261219))
    with open("analysis/zero_cols.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps({k: v for k, v in rec.items() if k != "zero_values"}))


if __name__ == "__main__":
    main()

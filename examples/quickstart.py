"""Quick start: load the five-round Midori64 network of seed 0, score fresh pairs and estimate the pairs it needs.

The pairs are generated with a seed that no training, validation or test set used. N_G is the Gaussian approximation
of the number of pairs needed for false-alarm and miss rates of 1% under the threshold test on the sum of the
calibrated per-pair log-likelihood ratios; the empirical value of this network is in analysis/empirical_n.jsonl.
Runs on a CPU in about two minutes. Run from the repository root: python examples/quickstart.py"""
import json, math, pathlib, sys

import numpy as np
import torch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nd.ciphers import CIPHERS
from nd.data import make_dataset, n_words
from nd.model import GohrNet

RUN = "a66377279c9d"                     # ten residual blocks, pair input, Delta_A = 0xa in s15, seed 0
N_PAIRS = 1 << 18
Z99 = 2.3263478740408408                 # standard normal 99% quantile

rec = next(r for r in map(json.loads, open("results_v2/results.jsonl", encoding="utf-8")) if r["run_id"] == RUN)
cipher = CIPHERS[rec["cipher"]]
delta = tuple(int(d, 16) for d in rec["delta"].split(","))
print(f"run {RUN}: {rec['cipher']}, {rec['rounds']} rounds, input difference {rec['delta']}, "
      f"{rec['depth']} residual blocks, {rec['params']} parameters")

X, y = make_dataset(cipher, N_PAIRS, rec["rounds"], delta, seed=20261211, rep=rec["rep"])
net = GohrNet(num_words=n_words(cipher, rec["rep"]), word_bits=cipher.WORD, depth=rec["depth"])
net.load_state_dict(torch.load(f"results_v2/{RUN}.pt", map_location="cpu"))
net.eval()
with torch.no_grad():
    z = np.concatenate([net(torch.from_numpy(X[i:i + (1 << 15)]).float()).view(-1).numpy()
                        for i in range(0, N_PAIRS, 1 << 15)]).astype(float)

a, b = rec["test"]["platt"]              # calibration of the logit, fitted on the validation pairs
llr = a * z + b
m1, s1, m0, s0 = llr[y == 1].mean(), llr[y == 1].std(), llr[y == 0].mean(), llr[y == 0].std()
n_g = ((Z99 * s0 + Z99 * s1) / (m1 - m0)) ** 2
print(f"{N_PAIRS} fresh pairs: accuracy {np.mean((z > 0) == (y == 1)):.4f} "
      f"(stored test set: {rec['test']['acc']:.4f})")
print(f"mean calibrated LLR: real {m1:+.5f}, random {m0:+.5f} nats per pair")
print(f"Gaussian estimate of the pairs needed for 1% error rates: N_G = 2^{math.log2(n_g):.2f}")

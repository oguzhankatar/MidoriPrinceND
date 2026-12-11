"""Large-sample check of a network that failed the success rule (GPU).

Mean network logit of real minus random pairs (fresh key per pair) on 2^log2_n pairs per class, its z value and the
Gaussian N_G. Detects signals far below the resolution of the 10^6-pair test set used by the success rule.
Usage: python -m scripts.neural_bigeval <run_id> <rounds> <delta hex (16 digits or short)> <log2_n> [cipher=prince]
Output: analysis/neural_bigeval.jsonl"""
import sys, json, math, time, zlib, subprocess
import torch
from scipy.stats import norm
from nd.midori_torch import MidoriTorch, _nibbles
from nd.prince_torch import PrinceTorch
from nd.model import GohrNet

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CIPHER = "prince" if "cipher=prince" in sys.argv else "midori64"
A = [a for a in sys.argv[1:] if a != "cipher=prince"]
mt = PrinceTorch(dev) if CIPHER == "prince" else MidoriTorch(dev)
CH = 1 << 20

if __name__ == "__main__":
    rid, r, dhex, lg = A[0], int(A[1]), A[2], int(A[3])
    rec = {json.loads(l)["run_id"]: json.loads(l) for l in open("results_v2/results.jsonl")}[rid]
    rep = rec["rep"]; nw = {"pair": 4, "pair_diff": 6, "diff": 2}[rep]
    m = GohrNet(num_words=nw, word_bits=32, depth=rec["depth"]).to(dev)
    m.load_state_dict(torch.load(f"results_v2/{rid}.pt", map_location=dev)); m.eval()
    din = torch.tensor(_nibbles(int(dhex, 16)), device=dev)
    seed = zlib.crc32(f"bigeval|{rid}|{r}|{dhex}|{lg}".encode())
    gen = torch.Generator(device=dev); gen.manual_seed(seed); t0 = time.time()
    s = {1: [0.0, 0.0], 0: [0.0, 0.0]}; n = 1 << lg
    ri = lambda k: torch.randint(0, 16, (k, 16), device=dev, generator=gen)
    for _ in range(n // CH):
        for y in (1, 0):
            k0, k1, p = ri(CH), ri(CH), ri(CH)
            p2 = p ^ din if y else ri(CH)
            c0, c1 = mt.encrypt(p, k0, k1, r), mt.encrypt(p2, k0, k1, r)
            parts = {"pair": [c0, c1], "pair_diff": [c0, c1, c0 ^ c1], "diff": [c0 ^ c1]}[rep]
            X = torch.cat([mt.bits(t) for t in parts], 1).float()
            with torch.no_grad():
                z = m(X).float().view(-1).double()
            s[y][0] += float(z.sum()); s[y][1] += float((z * z).sum())
    mu = {y: s[y][0] / n for y in s}; sd = {y: math.sqrt(s[y][1] / n - mu[y] ** 2) for y in s}
    diff = mu[1] - mu[0]; se = math.sqrt(sd[1] ** 2 / n + sd[0] ** 2 / n); zst = diff / se
    Z = norm.ppf(0.99)
    lng = math.log2(((Z * sd[0] + Z * sd[1]) / diff) ** 2) if diff > 0 else None
    out = dict(run_id=rid, cipher=CIPHER, rounds=r, delta=dhex, tag=rec["tag"], pairs_per_class=n, seed=seed,
               mean_real=mu[1], mean_random=mu[0], sd_real=sd[1], sd_random=sd[0], z=zst, log2_NG=lng,
               seconds=round(time.time() - t0, 1),
               git_commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    print(json.dumps(out)); open("analysis/neural_bigeval.jsonl", "a").write(json.dumps(out) + "\n")

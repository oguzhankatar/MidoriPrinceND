"""Offline computation times of the classical table estimators on an unshared GPU (for the cost comparison).
Run only when no other job uses the GPU (queue_29_timing.sh waits for that); the GPU utilisation and the compute
processes seen by nvidia-smi before and after are stored with the record. Each operation is timed three times
(wall clock, CUDA synchronised) and the median is reported.
Operations (Midori64, five rounds, Delta_A): Jeffreys tables from 5*10^6, 10^7 and 2^32 real pairs; regularised tables
(regemp, five-fold cross-validation included) from 5*10^6 pairs; the combined statistic with equal budget (tables from
4*10^6 pairs, logistic fit on 10^6 real and 10^6 random pairs).
Usage: python -m scripts.timing_rev   -> analysis/timing_rev.jsonl"""
import sys, json, time, subprocess, statistics
sys.argv = [sys.argv[0], "reps", "5", "a"]          # module-level argument parsing of scripts.classical_rev
import torch
import scripts.classical_rev as C
import scripts.classical_baselines as CB


def smi():
    q = lambda a: subprocess.run(["nvidia-smi", *a, "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    return dict(util=q(["--query-gpu=utilization.gpu,memory.used,power.draw"]),
                apps=q(["--query-compute-apps=pid,process_name,used_memory"]).splitlines())


def timed(fn, reps=3):
    ts = []
    for _ in range(reps):
        torch.cuda.synchronize(); t0 = time.time(); fn(); torch.cuda.synchronize(); ts.append(time.time() - t0)
    return dict(median_s=statistics.median(ts), all_s=ts)


if __name__ == "__main__":
    dn = torch.tensor(C._nibbles(0xa), device=C.dev); C.EN.DELTA = dn
    gen = torch.Generator(device=C.dev); gen.manual_seed(20261208)
    before = smi(); out = {}
    for name, n in (("jeffreys_5e6", 5_000_000), ("jeffreys_1e7", 10_000_000)):
        C.EST = "jeffreys"; out[name] = timed(lambda: C.tables(5, dn, n, gen))
    C.EST = "regemp"; out["regemp_5e6"] = timed(lambda: C.tables(5, dn, 5_000_000, gen))
    def combo():
        C.EST = "jeffreys"; Tb = C.tables(5, dn, 4_000_000, gen); F = []
        for real in (True, False):
            F.append(torch.cat([torch.cat([a, b.unsqueeze(1)], 1) for a, b in
                                (C.features(Tb, CB.pairs(m, 5, dn, real, gen)) for m in CB.chunks(1_000_000))]))
        C.fit_logistic(torch.stack([F[0][:, :4].sum(1), F[0][:, 4]], 1), torch.stack([F[1][:, :4].sum(1), F[1][:, 4]], 1))
    out["combo_equal"] = timed(combo)
    C.EST = "jeffreys"; out["jeffreys_2^32"] = timed(lambda: C.tables(5, dn, 1 << 32, gen), reps=1)
    after = smi()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    rec = dict(times=out, gpu=torch.cuda.get_device_name(0), smi_before=before, smi_after=after, git_commit=commit,
               utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    open("analysis/timing_rev.jsonl", "a").write(json.dumps(rec) + "\n")
    print(json.dumps(rec, indent=1))

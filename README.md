<div align="center">

# MidoriPrinceND

**Neural, output-difference and differential-linear distinguishers for round-reduced Midori64 and PRINCE, measured
in chosen-plaintext pairs at equal offline data**

[![Code: MIT](https://img.shields.io/badge/code-MIT-1D3557.svg)](LICENSE)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-1D3557.svg)](LICENSE-DATA)
[![Python 3.11](https://img.shields.io/badge/python-3.11-1D3557.svg)](https://www.python.org/)
[![PyTorch 2.11](https://img.shields.io/badge/PyTorch-2.11-2A6F6F.svg)](https://pytorch.org/)
[![Tests](https://github.com/oguzhankatar/MidoriPrinceND/actions/workflows/tests.yml/badge.svg)](https://github.com/oguzhankatar/MidoriPrinceND/actions/workflows/tests.yml)

[Overview](#overview) · [Results](#results) · [Installation](#installation) · [Quick start](#quick-start) ·
[Data](#data) · [Reproducing](#reproducing-the-results) · [Layout](#repository-layout) · [Citation](#citation)

</div>

---

A neural distinguisher is usually reported by its accuracy on single ciphertext pairs, which says neither how many
pairs a test needs nor whether a classical statistic would need fewer. This repository holds everything needed to
put both on the same footing for two lightweight block ciphers: the number of chosen-plaintext pairs N for which a
threshold test reaches false-alarm and miss rates of 1% under one unknown key.

- **Ciphers and distinguishers.** NumPy implementations of Midori64, PRINCE and Speck32/64, PyTorch versions of
  Midori64 and PRINCE checked against them, Gohr-type residual networks, likelihood-ratio statistics of the output
  difference (activity pattern, cells, 16-bit columns and their sum col4, with smoothed or regularised tables) and
  the published five-round differential-linear (DL) distinguisher of Midori64.
- **Every training run.** 143 runs on Midori64 and PRINCE with their records, model weights and training curves,
  and the three Speck32/64 runs that check the training pipeline against Gohr's accuracies.
- **Every measurement.** Empirical data complexities, table replicates, per-key requirements, key-mixture values,
  feature-use tests, the exact DL bias and the pre-specified evaluation on fresh data with its protocol.
- **Checks.** Test vectors and implementation tests, analysis tests and a release check of every file against its
  SHA-256.

## Overview

The data complexity N of a distinguisher is found by simulation: for each N on a grid, trials of N pairs are drawn,
each under a fresh random key, the per-pair statistic is summed over the pairs, and N_emp is the point at which the
1% quantile of the real-pair sums reaches the 99% quantile of the random-pair sums. Networks and classical tables
see the same real pairs: a network trained on 10<sup>7</sup> labelled pairs sees about 5·10<sup>6</sup> real
pairs, and the equal-data classical tables are estimated from 5·10<sup>6</sup> real pairs.

<p align="center"><img src="assets/overview.png" width="100%" alt="Pairs, per-pair statistics and the common scale"></p>

*(a) Real pairs (P, P ⊕ Δ) and random pairs, each under a fresh key. (b) The three per-pair statistics: the logit
of a residual network on the 128 ciphertext bits, the log-likelihood ratio of output-difference tables estimated
from real pairs, and the parity bit of the DL distinguisher. (c) The per-pair values are summed over N pairs under
one unknown key; N<sub>emp</sub> is the N at which a threshold meets both 1% error rates.*

## Results

<p align="center"><img src="assets/results.png" width="100%" alt="Pairs needed by networks and classical statistics"></p>

*(a) log<sub>2</sub> of the pairs needed for 1% error rates by the networks (range over the successful runs), by
col4 with tables from 2<sup>32</sup> and from 5·10<sup>6</sup> pairs, by the best classical statistic with tables
from 5·10<sup>6</sup> real pairs and by the DL statistic of Yan et al.; G: Gaussian estimate. (b) Pairs needed by
the networks relative to each classical reference (log<sub>2</sub> ratio; below zero the network needs fewer).*

**Equal offline data.** log<sub>2</sub> N<sub>emp</sub> with tables from 5·10<sup>6</sup> real pairs
(`analysis/classical_rev.jsonl`, `analysis/empirical_n.jsonl`).

| | Midori64, 5 rounds, Δ<sub>A</sub> | Midori64, 5 rounds, Δ<sub>DL</sub> | PRINCE, 4 S-layers |
|:--|:--:|:--:|:--:|
| ten-block networks, median (range) | 11.17 (10.93–11.87) | 9.54 (9.48–9.66) | 8.06 (7.99–8.08) |
| col4, smoothed tables | 11.50 (11.39–11.64) | 10.94 (10.82–11.11) | 7.92 (7.85–8.01) |
| col4, regularised tables | 11.10 (10.91–11.20) | 10.59 (10.51–10.70) | 7.87 (7.75–7.91) |
| combination, regularised tables | 10.99 [10.89, 11.07] | 9.67 [9.61, 9.77] | 7.91 [7.85, 8.02] |
| col4, tables from 2<sup>32</sup> pairs | 9.85 [9.78, 9.91] | 9.71 [9.64, 9.80] | 7.44 [7.38, 7.51] |

Δ<sub>A</sub> is 0xa in the last cell of Midori64, Δ<sub>DL</sub> the input difference of the five-round DL
distinguisher (0xa in cells 3, 9 and 12), and the PRINCE difference is 0x1 in nibble 7.

**Pre-specified evaluation on fresh data.** The stored networks and freshly estimated tables of a classical
statistic fixed in `analysis/confirm_protocol.md` before the run, on the same trials. Median paired difference of
log<sub>2</sub> N, network minus classical, with 95% bootstrap interval (`analysis/confirm_eval.jsonl`):

| | Midori64, 5 rounds, Δ<sub>A</sub> | Midori64, 5 rounds, Δ<sub>DL</sub> | PRINCE, 4 S-layers |
|:--|:--:|:--:|:--:|
| classical statistic | combination, regularised | combination, regularised | col4, regularised |
| network minus classical | +0.21 [+0.09, +0.31] | −0.15 [−0.22, −0.09] | +0.19 [+0.10, +0.26] |
| the same, validation pairs counted in the classical budget | +0.35 [+0.24, +0.44] | −0.14 [−0.20, −0.07] | +0.24 [+0.19, +0.32] |

The values for four to six rounds of Midori64 and four and five S-layers of PRINCE, including the DL statistic,
are in `analysis/empirical_n.jsonl` and `analysis/mixture_n.json`; every training run with its success decision is in
`analysis/run_ledger.csv`.

**Key dependence of the five-round DL bias.** Averaged over the other round keys, the bias of the five-round DL
distinguisher of Midori64 depends only on the round-key cell RK<sub>0</sub>[s11] = K<sub>0</sub>[s11] ⊕ 1. It takes
five exact values and is negative for the eight values with k<sub>45</sub> = k<sub>47</sub>, so a one-sided test
fails for half of the keys (`analysis/dl_exact_r5.json`, computed in exact rational arithmetic by
`scripts/dl_exact.py`).

<p align="center"><img src="assets/dl_key.png" width="100%" alt="Key dependence of the five-round DL bias"></p>

*(a) Mean change of the bias when one key bit is flipped: only bits 44–47, the cell K<sub>0</sub>[s11], matter.
(b) Bias for each value of K<sub>0</sub>[s11], measured on 2<sup>28</sup> pairs with all other key bits random per
pair (`analysis/dl_keybits_nibvals11_r5.json`), and its exact value. (c) Walsh coefficients of the bias
over the four bits. (d) Measured against exact bias for 128 random keys.*

## Installation

```bash
git clone https://github.com/oguzhankatar/MidoriPrinceND.git
cd MidoriPrinceND
pip install -r requirements-cpu.txt     # tests and examples on a CPU
pip install -r requirements.txt         # training and measurements (CUDA 12.8 build of PyTorch)
```

Python 3.11 with NumPy 1.26, SciPy 1.17 and PyTorch 2.11 is used throughout. The exact Windows environment of all
runs is in `environment-windows.yml` (conda) and `requirements-lock-windows.txt` (pip). The repository takes about
90 MB.

**Test scores.** The test logits and labels of every training run (`results_v2/scores/`, about 1 GB) are attached
to the [release](https://github.com/oguzhankatar/MidoriPrinceND/releases) as `MidoriPrinceND-scores-1.0.zip`.
The repository holds the score file that the tests and the example read; unpack the archive in the repository root
for the others. `SCORES.sha256` lists the SHA-256 of all 143 files, and the release check verifies every score file
that is present.

## Quick start

```bash
python examples/quickstart.py
```

loads the five-round Midori64 network of seed 0, scores 2<sup>18</sup> fresh pairs on a CPU and estimates the pairs
it needs:

```text
run a66377279c9d: midori64, 5 rounds, input difference 0x00000000,0x0000000a, 10 residual blocks, 133665 parameters
262144 fresh pairs: accuracy 0.5107 (stored test set: 0.5113)
mean calibrated LLR: real +0.00478, random -0.00481 nats per pair
Gaussian estimate of the pairs needed for 1% error rates: N_G = 2^11.57
```

The networks are `nd.model.GohrNet` instances; `nd.data.make_dataset` generates labelled pairs for any cipher,
input difference and input layout, and `python -m nd.train` trains and evaluates a network:

```bash
python -m nd.train --cipher midori64 --rounds 5 --delta 0x00000000,0x0000000a --rep pair --depth 10 \
    --n-train 10000000 --n-val 1000000 --n-test 1000000 --epochs 20 --seed 0 --out results_new
```

## Data

| Path | Content |
|:--|:--|
| `results_v2/results.jsonl` | one record per training run: configuration, seed, UTC times, code hashes, training history, test accuracy with Wilson interval, AUC with DeLong interval, calibration |
| `results_v2/<run_id>.pt` | weights of every run (`analysis/model_hashes.txt`: SHA-256) |
| `results_v2/scores/<run_id>.npz` | test logits and labels (release archive) |
| `results_baseline/` | Speck32/64 runs that check the training pipeline |
| `analysis/run_ledger.csv` | every run with its status, success decision and failure mode |
| `analysis/empirical_n.jsonl` | empirical data complexities of networks and classical statistics |
| `analysis/classical_rev.jsonl` | replicates of the equal-data tables with smoothed and regularised estimators, and the combinations |
| `analysis/neural_rev.jsonl` | epoch-selection and score-calibration checks of the networks |
| `analysis/confirm_eval.jsonl` | the pre-specified evaluation on fresh data (protocol: `analysis/confirm_protocol.md`) |
| `analysis/dl_exact_r5.json` | exact five-round DL bias per value of the key cell |
| `analysis/record_index.csv` | which record is behind each reported value |
| `analysis/record_status.csv` | every record file with the script and queues that wrote it |
| `probes/` | bias scores of all single-nibble input differences |

Every record stores its seed, its command-line arguments and, for most records, the commit of the code that wrote
it; the commit identifiers refer to the development history, which this repository does not include. Records that
were superseded are kept and marked in `analysis/record_index.csv`.

## Reproducing the results

On a CPU, in a few minutes:

```bash
bash reproduce_smoke.sh     # release check, implementation tests and analysis tests
```

`python validate_artifact.py .` checks every file against `MANIFEST.sha256` and the score files against
`SCORES.sha256`, and that every training run has its weights and every reported value its record.

The measurements need a CUDA GPU. They were run as numbered queue files, `scripts/queue_01_main.sh` to
`scripts/queue_35_confirm.sh`, one job at a time on one RTX 4090; `analysis/queue_commits.md` gives the commit that
added each queue file and `analysis/record_status.csv` the queues behind each record. One ten-block training run
takes about 14 minutes. `bash reproduce_evaluation.sh` reruns the pre-specified evaluation of the three equal-data
settings (about 3 hours) and appends its records to `analysis/confirm_eval.jsonl`, so run it on a copy.

## Repository layout

```text
nd/             ciphers (NumPy and PyTorch), data generation, network, training and statistics
scripts/        measurements, analyses and the queue files of all runs
tests/          test vectors, implementation tests and analysis tests
examples/       quickstart.py
analysis/       measurement records, run ledger and record index
results_v2/     training records and weights of the Midori64 and PRINCE runs
results_baseline/, results_midori/, results_smoke/   Speck32/64 check, early Midori64 runs, smoke runs
probes/         bias scores of the input differences
queue_logs/     console log of the streamed six-round run started from a five-round network
assets/         figures shown in this README
```

## Scope

The networks are Gohr-type residual networks trained with one recipe; the results say how they compare with
classical statistics of the output difference for the stated inputs, input differences and budgets, not how the
best possible network would do. The distinguishers cover round-reduced versions of the ciphers and do not approach
their security margins.

## Citation

If you use this code or these records, please cite:

```bibtex
@misc{katar2026midoriprincend,
  title        = {{MidoriPrinceND}: Neural, Output-Difference and Differential-Linear Distinguishers for
                  Round-Reduced {Midori64} and {PRINCE} at Equal Offline Data},
  author       = {Katar, Oguzhan},
  year         = {2026},
  howpublished = {\url{https://github.com/oguzhankatar/MidoriPrinceND}},
  note         = {Version 1.0}
}
```

## License

The code is released under the [MIT License](LICENSE). The records, model weights and scores are released
under [CC BY 4.0](LICENSE-DATA).

## Contact

Oguzhan Katar, Department of Software Engineering, Faculty of Technology, Firat University, Elazig, Türkiye ·
okatar@firat.edu.tr · ORCID [0000-0002-5628-3543](https://orcid.org/0000-0002-5628-3543)

Questions and corrections are welcome as [issues](https://github.com/oguzhankatar/MidoriPrinceND/issues).

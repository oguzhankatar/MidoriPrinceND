# Confirmatory evaluation on fresh data: protocol (fixed before the run)

Written and committed on 2026-12-11, before `scripts/confirm_eval.py` was run. The run records the SHA-256 of
this file. Nothing below was changed after the run started.

## Purpose

The headline comparisons of the study were measured with protocols that grew during the work. Many of the classical
variants were added after the first results had been seen. This evaluation re-measures the three headline settings
under one protocol fixed in advance, on fresh random streams, with:

- an explicit primary endpoint;
- paired comparisons;
- a final error-rate check on trials that were not used to choose N or the threshold.

## Settings and statistics

Three settings, as in Table 3 of the article:

| setting | cipher, rounds | input difference | primary classical statistic |
|---|---|---|---|
| S1 | Midori64, 5 rounds | Delta_A = 0xa | combination of the four column terms and the activity pattern, regularised tables |
| S2 | Midori64, 5 rounds | Delta_DL = 0xa00000a00a000 | combination, regularised tables |
| S3 | PRINCE, 4 S-box layers | 0x100000000 | col4, regularised tables |

**Networks.** Every successful ten-block network of the setting that enters Table 3, with its stored weights. Nothing is
retrained. Networks: S1 9, S2 10, S3 5.

**Classical statistics.** All tables and weights are newly estimated, with seeds `confirm|tables|<setting>|<name>`.

- **Budget A** (5·10^6 real pairs, the real pairs of the networks' training data):
  - col4 with smoothed tables (5·10^6 pairs);
  - col4 with regularised tables (5·10^6 pairs);
  - combination with smoothed and with regularised tables (tables 4·10^6, logistic fit 10^6 real and 10^6 random pairs).
- **Budget B** (5.5·10^6 real pairs: the budget A pairs plus the 5·10^5 real pairs of the networks' 10^6 validation
  pairs, which choose the epoch):
  - col4 with regularised tables (5.5·10^6 pairs);
  - combination with regularised tables (tables 4.5·10^6, fit 10^6).

**Structure-aware variants** (S1 only; a secondary analysis). The column values that are impossible for real pairs
(analysis/zero_cols.jsonl, derived from the cipher without data) are used as a veto. A trial in which any pair hits such
a value is decided "random". This is implemented by subtracting 10^4 from the score of every hitting pair. Applied to:

- col4 with smoothed tables;
- the combination with regularised tables;
- every network.

## Data sets

All statistics are evaluated on the same pairs within a set: same keys, plaintexts and classes.

| set | trials per class | use |
|---|---|---|
| A | 4000 real and 4000 random | N_emp on the grid (4 points per octave), with the fit of `scripts/empirical_n.py` (`nemp`); paired bootstrap, 1000 resamples of real and random trials, the same indices for every statistic |
| B | 10 000 random | threshold of each statistic: the 99% quantile of its sum over the first N_sel pairs, N_sel = round(N_emp from set A) |
| C | 10 000 real and 10 000 random | final check: miss rate and false-alarm rate at (N_sel, threshold from set B), with Clopper–Pearson 95% intervals |

Every trial has one fresh random key, as in the article.

**Grids** (Nmin–Nmax): S1 512–8192; S2 256–4096; S3 64–1024.

## Endpoints

**Primary endpoint, per setting.** For every network i, Delta_i = log2 N_emp(network i) − log2 N_emp(primary classical
statistic, budget A), on set A. Reported:

- the median of Delta_i over the networks;
- its paired-bootstrap 95% interval;
- the bootstrap fraction of resamples with median Delta < 0.

**Secondary endpoints:**

- Delta_i against the other budget A statistics and against the budget B statistics;
- per-network Delta_i with intervals;
- the set C miss and false-alarm rates of every statistic;
- for S1, N_emp of the structure-aware variants and Delta against the primary classical statistic with the veto.

**Reading.** A median Delta interval that excludes 0 is reported as a difference; otherwise as no detected difference. No
threshold for a "material" difference is set; the intervals are reported as they are.

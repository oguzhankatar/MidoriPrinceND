# Data complexity at alpha = beta = 1%

## Neural distinguishers (own test set, 10^6 pairs per run)

| cipher | rounds | delta | rep | tag | seed | acc | N_Gauss | log2 | N_bootstrap (grid) |
|---|---|---|---|---|---|---|---|---|---|
| midori64 | 4 | 0x00000000,0x00000002 | pair | liu_delta | 0 | 0.8720 | 8.45 | 3.08 | 9 |
| midori64 | 4 | 0x00000000,0x00000002 | pair | liu_delta | 1 | 0.8715 | 8.23 | 3.04 | 9 |
| midori64 | 4 | 0x00000000,0x00000002 | pair | liu_delta | 2 | 0.8716 | 7.78 | 2.96 | 8 |
| midori64 | 4 | 0x00000000,0x00000002 | pair_diff | liu_delta_rep | 0 | 0.8715 | 9.41 | 3.23 | 10 |
| midori64 | 4 | 0x00000000,0x00000002 | pair_diff | liu_delta_rep | 1 | 0.8719 | 8.32 | 3.06 | 9 |
| midori64 | 4 | 0x00000000,0x00000002 | pair_diff | liu_delta_rep | 2 | 0.8720 | 8.47 | 3.08 | 9 |
| midori64 | 4 | 0x00000000,0x0000000a | diff | rep_diff | 0 | 0.8703 | 7.69 | 2.94 | 8 |
| midori64 | 4 | 0x00000000,0x0000000a | diff | rep_diff | 1 | 0.8699 | 10.2 | 3.35 | 11 |
| midori64 | 4 | 0x00000000,0x0000000a | diff | rep_diff | 2 | 0.8706 | 7.7 | 2.94 | 8 |
| midori64 | 4 | 0x00000000,0x0000000a | pair | abl_depth1 | 0 | 0.8669 | 7.4 | 2.89 | 8 |
| midori64 | 4 | 0x00000000,0x0000000a | pair | abl_depth1 | 1 | 0.8660 | 7.51 | 2.91 | 8 |
| midori64 | 4 | 0x00000000,0x0000000a | pair | abl_depth1 | 2 | 0.8662 | 6.96 | 2.80 | 7 |
| midori64 | 4 | 0x00000000,0x0000000a | pair | main | 0 | 0.8707 | 7.11 | 2.83 | 7 |
| midori64 | 4 | 0x00000000,0x0000000a | pair | main | 1 | 0.8695 | 8.03 | 3.00 | 8 |
| midori64 | 4 | 0x00000000,0x0000000a | pair | main | 2 | 0.8693 | 8.03 | 3.01 | 8 |
| midori64 | 4 | 0x00000000,0x0000000a | pair | main | 3 | 0.8684 | 6.75 | 2.76 | 7 |
| midori64 | 4 | 0x00000000,0x0000000a | pair | main | 4 | 0.8713 | 6.33 | 2.66 | 7 |
| midori64 | 4 | 0x00000000,0x0000000a | pair_diff | rep_pairdiff | 0 | 0.8709 | 6.94 | 2.79 | 7 |
| midori64 | 4 | 0x00000000,0x0000000a | pair_diff | rep_pairdiff | 1 | 0.8704 | 7.71 | 2.95 | 8 |
| midori64 | 4 | 0x00000000,0x0000000a | pair_diff | rep_pairdiff | 2 | 0.8704 | 7.23 | 2.85 | 8 |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta | 0 | 0.5000 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta | 1 | 0.4999 | 1.37e+06 | 20.38 | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta | 2 | 0.5005 | 2.74e+07 | 24.71 | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta | 3 | 0.5002 | 8.54e+05 | 19.70 | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta | 4 | 0.5007 | 9.58e+06 | 23.19 | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta_confirm | 5 | 0.4999 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta_confirm | 6 | 0.5004 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta_confirm | 7 | 0.5000 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta_confirm | 8 | 0.5000 | 3.94e+07 | 25.23 | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | liu_delta_confirm | 9 | 0.5005 | 1.28e+06 | 20.29 | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | opt_dl_depth1 | 0 | 0.4995 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | opt_dl_depth1 | 1 | 0.4997 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | opt_dl_depth1 | 2 | 0.5006 | 1.92e+09 | 30.84 | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | opt_dl_stream40 | 0 | 0.5000 | 8.24e+07 | 26.30 | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | opt_dl_stream40 | 1 | 0.5002 | 7.66e+06 | 22.87 | None |
| midori64 | 5 | 0x00000000,0x00000002 | pair | opt_dl_stream40 | 2 | 0.5007 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x0000000a | diff | rep_diff | 0 | 0.5118 | 2.59e+03 | 11.34 | 2590 |
| midori64 | 5 | 0x00000000,0x0000000a | diff | rep_diff | 1 | 0.5114 | 2.51e+03 | 11.29 | 2757 |
| midori64 | 5 | 0x00000000,0x0000000a | diff | rep_diff | 2 | 0.5116 | 2.5e+03 | 11.29 | 2503 |
| midori64 | 5 | 0x00000000,0x0000000a | diff | rep_diff | 3 | 0.5120 | 2.39e+03 | 11.22 | 2388 |
| midori64 | 5 | 0x00000000,0x0000000a | diff | rep_diff | 4 | 0.5113 | 2.47e+03 | 11.27 | 2722 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | abl_depth1 | 0 | 0.5111 | 2.79e+03 | 11.45 | 2789 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | abl_depth1 | 1 | 0.5096 | 3.21e+03 | 11.65 | 3527 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | abl_depth1 | 2 | 0.5111 | 2.69e+03 | 11.39 | 2960 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | abl_ntrain1e6 | 0 | 0.4998 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x0000000a | pair | abl_ntrain1e6 | 1 | 0.4996 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x0000000a | pair | abl_ntrain1e6 | 2 | 0.5006 | 1.98e+06 | 20.91 | None |
| midori64 | 5 | 0x00000000,0x0000000a | pair | long_stream40 | 0 | 0.5121 | 2.97e+03 | 11.54 | 2973 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | long_stream40 | 1 | 0.5089 | 3.65e+03 | 11.83 | 3646 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | long_stream40 | 2 | 0.5113 | 3.03e+03 | 11.57 | 3032 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 0 | 0.5113 | 2.92e+03 | 11.51 | 3213 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 1 | 0.4998 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 2 | 0.5104 | 2.65e+03 | 11.37 | 2920 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 3 | 0.5112 | 2.43e+03 | 11.25 | 2677 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 4 | 0.5100 | 3.24e+03 | 11.66 | 3240 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 5 | 0.5095 | 2.98e+03 | 11.54 | 2977 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 6 | 0.5105 | 2.82e+03 | 11.46 | 3101 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 7 | 0.5071 | 4.36e+03 | 12.09 | 4365 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 8 | 0.5099 | 3.1e+03 | 11.60 | 3096 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | main | 9 | 0.5099 | 2.94e+03 | 11.52 | 2940 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | staged_from_r4 | 0 | 0.5114 | 2.82e+03 | 11.46 | 2819 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | staged_from_r4 | 1 | 0.5001 | 7.82e+07 | 26.22 | None |
| midori64 | 5 | 0x00000000,0x0000000a | pair | staged_from_r4 | 2 | 0.5005 | inf | inf | None |
| midori64 | 5 | 0x00000000,0x0000000a | pair | staged_from_r4 | 3 | 0.5041 | 3.58e+04 | 15.13 | 39335 |
| midori64 | 5 | 0x00000000,0x0000000a | pair | staged_from_r4 | 4 | 0.5103 | 2.97e+03 | 11.54 | 2974 |
| midori64 | 5 | 0x00000000,0x0000000a | pair_swap | layout_swap | 0 | 0.5098 | 3.63e+03 | 11.82 | 3626 |
| midori64 | 5 | 0x00000000,0x0000000a | pair_swap | layout_swap | 1 | 0.5103 | 2.66e+03 | 11.38 | 2657 |
| midori64 | 5 | 0x00000000,0x0000000a | pair_swap | layout_swap | 2 | 0.5107 | 2.86e+03 | 11.48 | 2862 |
| midori64 | 5 | 0x00000000,0x0000000a | pair_x13 | layout_x13 | 0 | 0.5063 | 1.34e+04 | 13.71 | 22795 |
| midori64 | 5 | 0x00000000,0x0000000a | pair_x13 | layout_x13 | 2 | 0.5094 | 3.59e+03 | 11.81 | 3954 |
| midori64 | 5 | 0x000a0000,0x0a00a000 | pair | yan_delta | 0 | 0.5203 | 647 | 9.34 | None |
| midori64 | 5 | 0x000a0000,0x0a00a000 | pair | yan_delta | 1 | 0.5190 | 654 | 9.35 | None |
| midori64 | 5 | 0x000a0000,0x0a00a000 | pair | yan_delta | 2 | 0.5205 | 633 | 9.31 | 1077 |
| prince | 4 | 0x00000001,0x00000000 | pair | symmetric | 0 | 0.5380 | 298 | 8.22 | 506 |
| prince | 4 | 0x00000001,0x00000000 | pair | symmetric | 1 | 0.5378 | 291 | 8.18 | 407 |
| prince | 4 | 0x00000001,0x00000000 | pair | symmetric | 2 | 0.5382 | 294 | 8.20 | 500 |
| prince | 5 | 0x00000001,0x00000000 | pair | asym_2_1 | 0 | 0.5000 | 5.21e+06 | 22.31 | None |
| prince | 5 | 0x00000001,0x00000000 | pair | asym_2_1 | 1 | 0.4998 | inf | inf | None |
| prince | 5 | 0x00000001,0x00000000 | pair | asym_2_1 | 2 | 0.4990 | inf | inf | None |
| prince | 5 | 0x00000001,0x00000000 | pair | opt_prince_depth1 | 0 | 0.4996 | inf | inf | None |
| prince | 5 | 0x00000001,0x00000000 | pair | opt_prince_depth1 | 2 | 0.5006 | inf | inf | None |
| prince | 5 | 0x00000001,0x00000000 | pair | opt_prince_lowlr40 | 0 | 0.5001 | 1.56e+07 | 23.90 | None |
| prince | 5 | 0x00000001,0x00000000 | pair | opt_prince_lowlr40 | 1 | 0.5003 | 4.83e+07 | 25.53 | None |
| prince | 5 | 0x00000001,0x00000000 | pair | opt_prince_lowlr40 | 2 | 0.4995 | inf | inf | None |
| prince | 6 | 0x00000001,0x00000000 | pair | symmetric | 0 | 0.5000 | inf | inf | None |
| prince | 6 | 0x00000001,0x00000000 | pair | symmetric | 1 | 0.4999 | inf | inf | None |
| prince | 6 | 0x00000001,0x00000000 | pair | symmetric | 2 | 0.5016 | 9.84e+05 | 19.91 | None |

## DL distinguishers of Yan et al. (CANS 2024), biases as published and as measured here

| rounds | source of eps | log2 abs(eps) | N_Gauss | log2 N |
|---|---|---|---|---|
| 4 | Yan exp. | -3.20 | 457 | 8.84 |
| 4 | Yan est. | -3.19 | 451 | 8.82 |
| 4 | ours, random key per pair (n=2^22) | -3.19 | 451 | 8.82 |
| 5 | Yan exp. | -7.98 | 3.45e+05 | 18.40 |
| 5 | Yan est. | -7.83 | 2.8e+05 | 18.10 |
| 5 | ours, random key per pair (n=2^28) | -9.44 | 2.61e+06 | 21.31 |
| 5 | ours, fixed key: RMS minus noise over 128 keys | -7.88 | 3.02e+05 | 18.20 |
| 5 | ours, fixed key: mean abs over 128 keys | -8.12 | 4.2e+05 | 18.68 |
| 5 | ours, fixed key: median key (abs eps, 128 keys; per-key SE 2^-11.5) | -8.71 | 9.43e+05 | 19.85 |
| 5 | ours, fixed key: 90th-percentile key (abs eps, 128 keys) | -7.03 | 9.2e+04 | 16.49 |
| 6 | Yan exp. | -13.30 | 5.5e+08 | 29.04 |
| 6 | Yan est. | -14.43 | 2.64e+09 | 31.30 |
| 6 | ours, random key per pair (n=2^32) | -15.25 | 8.27e+09 | 32.95 |
| 6 | ours, fixed key: RMS minus noise over 32 keys | -13.35 | 5.9e+08 | 29.13 |
| 6 | ours, fixed key: mean abs over 32 keys | -14.26 | 2.08e+09 | 30.96 |
| 6 | ours, fixed key: median key (abs eps, 32 keys; per-key SE 2^-16.0) | -15.53 | 1.2e+10 | 33.49 |
| 6 | ours, fixed key: 90th-percentile key (abs eps, 32 keys) | -12.65 | 2.24e+08 | 27.74 |

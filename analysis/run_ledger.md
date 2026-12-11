# Run ledger

Success rule: own-test mean-logit difference z > 3; earlier rule (v1): best validation accuracy > 0.5015.

| cipher | rounds | tag | Delta | input | depth | train pairs | epochs | runs | success (test rule) | CP 95% | success (v1 rule) | balanced acc. of successful runs | failure modes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| midori64 | 5 | main | 0x00000000,0x0000000a | pair | 10 | 10000000 | 20 | 10 | 9/10 | [0.555, 0.997] | 9/10 | 0.5071–0.5113 | s1: constant |
| midori64 | 4 | main | 0x00000000,0x0000000a | pair | 10 | 10000000 | 20 | 5 | 5/5 | [0.478, 1.000] | 5/5 | 0.8684–0.8713 | — |
| midori64 | 4 | liu_delta | 0x00000000,0x00000002 | pair | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.8715–0.8720 | — |
| midori64 | 4 | liu_delta_rep | 0x00000000,0x00000002 | pair_diff | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.8715–0.8721 | — |
| midori64 | 4 | rep_pairdiff | 0x00000000,0x0000000a | pair_diff | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.8705–0.8709 | — |
| prince | 4 | symmetric | 0x00000001,0x00000000 | pair | 10 | 10000000 | 20 | 5 | 5/5 | [0.478, 1.000] | 5/5 | 0.5374–0.5381 | — |
| midori64 | 5 | staged_from_r4 | 0x00000000,0x0000000a | pair | 10 | 10000000 | 20 | 5 | 3/5 | [0.147, 0.947] | 3/5 | 0.5044–0.5114 | s1: chance, s2: chance |
| midori64 | 5 | liu_delta | 0x00000000,0x00000002 | pair | 10 | 10000000 | 20 | 5 | 0/5 | [0.000, 0.522] | 0/5 | — | s0: constant, s1: constant, s2: chance, s3: chance, s4: constant |
| prince | 5 | asym_2_1 | 0x00000001,0x00000000 | pair | 10 | 10000000 | 20 | 5 | 0/5 | [0.000, 0.522] | 0/5 | — | s0: constant, s1: chance, s2: chance, s3: chance, s4: constant |
| prince | 6 | symmetric | 0x00000001,0x00000000 | pair | 10 | 10000000 | 20 | 3 | 0/3 | [0.000, 0.708] | 0/3 | — | s0: constant, s1: constant, s2: chance |
| midori64 | 5 | abl_depth1 | 0x00000000,0x0000000a | pair | 1 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5095–0.5111 | — |
| midori64 | 4 | abl_depth1 | 0x00000000,0x0000000a | pair | 1 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.8660–0.8669 | — |
| midori64 | 5 | abl_ntrain1e6 | 0x00000000,0x0000000a | pair | 10 | 1000000 | 20 | 3 | 0/3 | [0.000, 0.708] | 0/3 | — | s0: overfit, s1: overfit, s2: overfit |
| midori64 | 5 | rep_diff | 0x00000000,0x0000000a | diff | 10 | 10000000 | 20 | 5 | 5/5 | [0.478, 1.000] | 5/5 | 0.5113–0.5121 | — |
| midori64 | 4 | rep_diff | 0x00000000,0x0000000a | diff | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.8699–0.8706 | — |
| midori64 | 5 | liu_delta_confirm | 0x00000000,0x00000002 | pair | 10 | 10000000 | 20 | 5 | 0/5 | [0.000, 0.522] | 0/5 | — | s5: chance, s6: chance, s7: constant, s8: chance, s9: chance |
| midori64 | 5 | long_stream40 | 0x00000000,0x0000000a | pair | 10 | 400000000 | 40 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5088–0.5121 | — |
| midori64 | 5 | opt_dl_depth1 | 0x00000000,0x00000002 | pair | 1 | 10000000 | 20 | 3 | 0/3 | [0.000, 0.708] | 0/3 | — | s0: chance, s1: chance, s2: constant |
| midori64 | 5 | opt_dl_stream40 | 0x00000000,0x00000002 | pair | 10 | 400000000 | 40 | 3 | 0/3 | [0.000, 0.708] | 0/3 | — | s0: constant, s1: chance, s2: chance |
| prince | 5 | opt_prince_depth1 | 0x00000001,0x00000000 | pair | 1 | 10000000 | 20 | 3 | 0/3 | [0.000, 0.708] | 0/3 | — | s0: chance, s1: chance, s2: constant |
| midori64 | 5 | layout_swap | 0x00000000,0x0000000a | pair_swap | 1 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5103–0.5116 | — |
| midori64 | 5 | layout_swap | 0x00000000,0x0000000a | pair_swap | 10 | 10000000 | 20 | 1 | 1/1 | [0.025, 1.000] | 1/1 | 0.5098–0.5098 | — |
| prince | 5 | opt_prince_lowlr40 | 0x00000001,0x00000000 | pair | 10 | 10000000 | 40 | 3 | 0/3 | [0.000, 0.708] | 0/3 | — | s0: chance, s1: chance, s2: chance |
| midori64 | 5 | yan_delta | 0x000a0000,0x0a00a000 | pair | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5190–0.5203 | — |
| midori64 | 5 | layout_x13 | 0x00000000,0x0000000a | pair_x13 | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5063–0.5106 | — |
| midori64 | 5 | yan_delta_confirm | 0x000a0000,0x0a00a000 | pair | 10 | 10000000 | 20 | 7 | 7/7 | [0.590, 1.000] | 7/7 | 0.5191–0.5202 | — |
| midori64 | 5 | liu_delta_diff | 0x00000000,0x00000002 | diff | 10 | 10000000 | 20 | 3 | 2/3 | [0.094, 0.992] | 2/3 | 0.5118–0.5120 | s0: chance |
| midori64 | 5 | ckpt_main_rerun | 0x00000000,0x0000000a | pair | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5110–0.5119 | — |
| midori64 | 5 | grid_pairdiff | 0x00000000,0x0000000a | pair_diff | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5103–0.5108 | — |
| midori64 | 5 | grid_lowlr40 | 0x00000000,0x0000000a | pair | 10 | 10000000 | 40 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5088–0.5101 | — |
| prince | 5 | grid_stream40 | 0x00000001,0x00000000 | pair | 10 | 400000000 | 40 | 3 | 0/3 | [0.000, 0.708] | 0/3 | — | s0: chance, s1: chance, s2: constant |
| prince | 4 | grid_lowlr40 | 0x00000001,0x00000000 | pair | 10 | 10000000 | 40 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5303–0.5320 | — |
| prince | 4 | grid_depth1 | 0x00000001,0x00000000 | pair | 1 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5367–0.5380 | — |
| prince | 5 | grid_diff | 0x00000001,0x00000000 | diff | 10 | 10000000 | 20 | 3 | 0/3 | [0.000, 0.708] | 0/3 | — | s0: chance, s1: chance, s2: chance |
| prince | 4 | grid_diff | 0x00000001,0x00000000 | diff | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5375–0.5383 | — |
| prince | 5 | grid_pairdiff | 0x00000001,0x00000000 | pair_diff | 10 | 10000000 | 20 | 3 | 0/3 | [0.000, 0.708] | 0/3 | — | s0: chance, s1: chance, s2: constant |
| prince | 4 | grid_pairdiff | 0x00000001,0x00000000 | pair_diff | 10 | 10000000 | 20 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5379–0.5381 | — |
| prince | 4 | grid_stream40 | 0x00000001,0x00000000 | pair | 10 | 400000000 | 40 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.5420–0.5431 | — |
| midori64 | 4 | grid_stream40 | 0x00000000,0x0000000a | pair | 10 | 400000000 | 40 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.8734–0.8743 | — |
| midori64 | 4 | grid_lowlr40 | 0x00000000,0x0000000a | pair | 10 | 10000000 | 40 | 3 | 3/3 | [0.292, 1.000] | 3/3 | 0.8660–0.8679 | — |

## Runs not in the main ledger

| location | cipher | rounds | input | seed | train pairs | epochs | test acc. | reason |
|---|---|---|---|---|---|---|---|---|
| results_midori | midori64 | 4 | pair | 0 | 10000000 | 20 | 0.870095 | pilot runs before the final protocol (same settings, superseded by tag main) |
| results_midori | midori64 | 5 | pair | 0 | 10000000 | 20 | 0.510616 | pilot runs before the final protocol (same settings, superseded by tag main) |
| results_smoke | speck32_64 | 5 | pair | 99 | 200000 | 3 | 0.875955 | smoke tests of the pipeline (2-3 epochs, 10^5-2*10^5 pairs) |
| results_smoke | speck32_64 | 5 | pair | 99 | 100000 | 2 | 0.8505 | smoke tests of the pipeline (2-3 epochs, 10^5-2*10^5 pairs) |
| results_smoke | midori64 | 4 | pair_diff | 99 | 100000 | 2 | 0.67844 | smoke tests of the pipeline (2-3 epochs, 10^5-2*10^5 pairs) |
| results_smoke | prince_fwd_bspm | 6 | diff | 99 | 100000 | 2 | 0.4977 | smoke tests of the pipeline (2-3 epochs, 10^5-2*10^5 pairs) |
| results_smoke | midori64 | 4 | pair_diff | 99 | 100000 | 2 | 0.69652 | smoke tests of the pipeline (2-3 epochs, 10^5-2*10^5 pairs) |
| results_smoke | midori64 | 4 | pair | 99 | 100000 | 2 | 0.72864 | smoke tests of the pipeline (2-3 epochs, 10^5-2*10^5 pairs) |
| results_baseline | speck32_64 | 5 | pair | 0 | 10000000 | 20 | 0.927195 | Speck32/64 sanity check of the training code |
| results_baseline | speck32_64 | 6 | pair | 0 | 10000000 | 20 | 0.787201 | Speck32/64 sanity check of the training code |
| results_baseline | speck32_64 | 7 | pair | 0 | 10000000 | 20 | 0.614924 | Speck32/64 sanity check of the training code |
| queue_logs/m64_r6_stream_from_r5s3_s0.log | midori64 | 6 | pair | 0 | 10^7 fresh per epoch | 8 (stopped) | — | direct six-round training with fresh data, warm start from the 5-round seed-3 model; loss at ln 2 for 8 epochs; stopped |

## All reported runs

| run | tag | cipher | r | Delta | input | seed | depth | acc | bal. acc | AUC | z_test | success | failure mode | commit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a66377279c9d | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 0 | 10 | 0.5113 | 0.5113 | 0.5183 | 41.74 | 1 | — | b53e8c4 |
| 817a2949ef2d | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 1 | 10 | 0.4998 | 0.5000 | 0.4998 | -1.22 | 0 | constant | 21eb04a |
| 695f9e4712c8 | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 2 | 10 | 0.5104 | 0.5104 | 0.5178 | 43.63 | 1 | — | 21eb04a |
| 5e1da3568d0b | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 3 | 10 | 0.5112 | 0.5112 | 0.5196 | 44.88 | 1 | — | 21eb04a |
| 99220db50b03 | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 4 | 10 | 0.5100 | 0.5102 | 0.5175 | 38.0 | 1 | — | 21eb04a |
| d817e57f25e8 | main | midori64 | 4 | 0x00000000,0x0000000a | pair | 0 | 10 | 0.8707 | 0.8707 | 0.9507 | 680.59 | 1 | — | 21eb04a |
| 76823cba3592 | main | midori64 | 4 | 0x00000000,0x0000000a | pair | 1 | 10 | 0.8695 | 0.8695 | 0.9497 | 639.21 | 1 | — | 50fe6d4 |
| 6c32ef4257ca | main | midori64 | 4 | 0x00000000,0x0000000a | pair | 2 | 10 | 0.8693 | 0.8694 | 0.9498 | 639.31 | 1 | — | 50fe6d4 |
| bf17abeb10c0 | main | midori64 | 4 | 0x00000000,0x0000000a | pair | 3 | 10 | 0.8684 | 0.8684 | 0.9491 | 699.68 | 1 | — | 50fe6d4 |
| 198d21566c20 | main | midori64 | 4 | 0x00000000,0x0000000a | pair | 4 | 10 | 0.8713 | 0.8713 | 0.9509 | 737.58 | 1 | — | 50fe6d4 |
| 98584dff8ecb | liu_delta | midori64 | 4 | 0x00000000,0x00000002 | pair | 0 | 10 | 0.8720 | 0.8720 | 0.9500 | 609.29 | 1 | — | 50fe6d4 |
| 44f43ba25cd5 | liu_delta | midori64 | 4 | 0x00000000,0x00000002 | pair | 1 | 10 | 0.8715 | 0.8715 | 0.9494 | 623.37 | 1 | — | 26e827c |
| b6401ed86240 | liu_delta | midori64 | 4 | 0x00000000,0x00000002 | pair | 2 | 10 | 0.8716 | 0.8716 | 0.9498 | 643.45 | 1 | — | fc9bae5 |
| a5639483162b | liu_delta_rep | midori64 | 4 | 0x00000000,0x00000002 | pair_diff | 0 | 10 | 0.8715 | 0.8715 | 0.9498 | 580.67 | 1 | — | fc9bae5 |
| 21975c2cf468 | liu_delta_rep | midori64 | 4 | 0x00000000,0x00000002 | pair_diff | 1 | 10 | 0.8719 | 0.8719 | 0.9497 | 618.64 | 1 | — | fc9bae5 |
| e17ccc829e85 | liu_delta_rep | midori64 | 4 | 0x00000000,0x00000002 | pair_diff | 2 | 10 | 0.8720 | 0.8721 | 0.9501 | 612.81 | 1 | — | fc9bae5 |
| af25c087b9a0 | rep_pairdiff | midori64 | 4 | 0x00000000,0x0000000a | pair_diff | 0 | 10 | 0.8709 | 0.8709 | 0.9507 | 688.2 | 1 | — | fc9bae5 |
| e5e47228ccba | rep_pairdiff | midori64 | 4 | 0x00000000,0x0000000a | pair_diff | 1 | 10 | 0.8704 | 0.8705 | 0.9503 | 648.82 | 1 | — | fc9bae5 |
| 83143e226425 | rep_pairdiff | midori64 | 4 | 0x00000000,0x0000000a | pair_diff | 2 | 10 | 0.8704 | 0.8705 | 0.9505 | 678.11 | 1 | — | fc9bae5 |
| ba865f9ceb23 | symmetric | prince | 4 | 0x00000001,0x00000000 | pair | 0 | 10 | 0.5380 | 0.5380 | 0.5564 | 128.46 | 1 | — | fc9bae5 |
| cdc191235452 | symmetric | prince | 4 | 0x00000001,0x00000000 | pair | 1 | 10 | 0.5378 | 0.5377 | 0.5565 | 130.33 | 1 | — | f3b0d09 |
| 22c7d9d462c1 | symmetric | prince | 4 | 0x00000001,0x00000000 | pair | 2 | 10 | 0.5382 | 0.5381 | 0.5564 | 128.62 | 1 | — | e28ce7e |
| 92c0c2e3e691 | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 5 | 10 | 0.5095 | 0.5097 | 0.5165 | 39.66 | 1 | — | 43a7759 |
| 67f18e99c4c1 | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 6 | 10 | 0.5105 | 0.5105 | 0.5177 | 41.08 | 1 | — | 093cf60 |
| 8cc4a23b3fc3 | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 7 | 10 | 0.5071 | 0.5071 | 0.5126 | 33.84 | 1 | — | 01eccc0 |
| 72a27fcba464 | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 8 | 10 | 0.5099 | 0.5099 | 0.5163 | 38.78 | 1 | — | 01eccc0 |
| 78b13c893aa7 | main | midori64 | 5 | 0x00000000,0x0000000a | pair | 9 | 10 | 0.5099 | 0.5099 | 0.5173 | 39.93 | 1 | — | 01eccc0 |
| 700b12df4ed5 | staged_from_r4 | midori64 | 5 | 0x00000000,0x0000000a | pair | 0 | 10 | 0.5114 | 0.5114 | 0.5189 | 42.38 | 1 | — | 01eccc0 |
| 2d6deb924404 | staged_from_r4 | midori64 | 5 | 0x00000000,0x0000000a | pair | 1 | 10 | 0.5001 | 0.5000 | 0.5012 | 0.26 | 0 | chance | 01eccc0 |
| b2a3257c4d2a | staged_from_r4 | midori64 | 5 | 0x00000000,0x0000000a | pair | 2 | 10 | 0.5005 | 0.5003 | 0.5007 | -0.27 | 0 | chance | 01eccc0 |
| ea3154a7046d | staged_from_r4 | midori64 | 5 | 0x00000000,0x0000000a | pair | 3 | 10 | 0.5041 | 0.5044 | 0.5050 | 12.3 | 1 | — | 01eccc0 |
| 1b6d10457283 | staged_from_r4 | midori64 | 5 | 0x00000000,0x0000000a | pair | 4 | 10 | 0.5103 | 0.5102 | 0.5177 | 42.06 | 1 | — | 01eccc0 |
| f27df5d70e80 | liu_delta | midori64 | 5 | 0x00000000,0x00000002 | pair | 0 | 10 | 0.5000 | 0.5000 | 0.4995 | -0.72 | 0 | constant | 01eccc0 |
| ad9b1630b102 | liu_delta | midori64 | 5 | 0x00000000,0x00000002 | pair | 1 | 10 | 0.4999 | 0.5000 | 0.5014 | 1.99 | 0 | constant | eaf87eb |
| c32ad7ece556 | liu_delta | midori64 | 5 | 0x00000000,0x00000002 | pair | 2 | 10 | 0.5005 | 0.4999 | 0.5002 | 0.44 | 0 | chance | eaf87eb |
| 896c418cb53d | liu_delta | midori64 | 5 | 0x00000000,0x00000002 | pair | 3 | 10 | 0.5002 | 0.5006 | 0.5011 | 2.52 | 0 | chance | eaf87eb |
| 027781c24eef | liu_delta | midori64 | 5 | 0x00000000,0x00000002 | pair | 4 | 10 | 0.5007 | 0.5000 | 0.5000 | 0.75 | 0 | constant | eaf87eb |
| fb5b47eee718 | asym_2_1 | prince | 5 | 0x00000001,0x00000000 | pair | 0 | 10 | 0.5000 | 0.5000 | 0.5011 | 1.02 | 0 | constant | 0188d83 |
| ef03cd968fc5 | asym_2_1 | prince | 5 | 0x00000001,0x00000000 | pair | 1 | 10 | 0.4998 | 0.4999 | 0.4993 | -1.19 | 0 | chance | e868645 |
| efc07e8a565a | asym_2_1 | prince | 5 | 0x00000001,0x00000000 | pair | 2 | 10 | 0.4990 | 0.4994 | 0.4997 | -0.9 | 0 | chance | e868645 |
| cd10768d6841 | symmetric | prince | 6 | 0x00000001,0x00000000 | pair | 0 | 10 | 0.5000 | 0.5000 | 0.5000 | -0.47 | 0 | constant | e868645 |
| a38fc1b09d28 | symmetric | prince | 6 | 0x00000001,0x00000000 | pair | 1 | 10 | 0.4999 | 0.5000 | 0.5000 | 0.0 | 0 | constant | e868645 |
| 74cc1c18ed89 | symmetric | prince | 6 | 0x00000001,0x00000000 | pair | 2 | 10 | 0.5016 | 0.5012 | 0.5013 | 2.35 | 0 | chance | e868645 |
| 76ba558c9c24 | abl_depth1 | midori64 | 5 | 0x00000000,0x0000000a | pair | 0 | 1 | 0.5111 | 0.5111 | 0.5185 | 42.08 | 1 | — | e868645 |
| 06eecbf436fb | abl_depth1 | midori64 | 5 | 0x00000000,0x0000000a | pair | 1 | 1 | 0.5096 | 0.5095 | 0.5166 | 39.12 | 1 | — | 5a151cd |
| 29f89ab7eb28 | abl_depth1 | midori64 | 5 | 0x00000000,0x0000000a | pair | 2 | 1 | 0.5111 | 0.5110 | 0.5187 | 42.05 | 1 | — | 5a151cd |
| 867fe4f4266c | abl_depth1 | midori64 | 4 | 0x00000000,0x0000000a | pair | 0 | 1 | 0.8669 | 0.8669 | 0.9480 | 675.54 | 1 | — | 5a151cd |
| f45c3549e252 | abl_depth1 | midori64 | 4 | 0x00000000,0x0000000a | pair | 1 | 1 | 0.8660 | 0.8660 | 0.9474 | 664.41 | 1 | — | 5a151cd |
| 8f71f0a7a051 | abl_depth1 | midori64 | 4 | 0x00000000,0x0000000a | pair | 2 | 1 | 0.8662 | 0.8662 | 0.9478 | 699.53 | 1 | — | 5a151cd |
| 5bc67480c33b | abl_ntrain1e6 | midori64 | 5 | 0x00000000,0x0000000a | pair | 0 | 10 | 0.4998 | 0.4998 | 0.4997 | -0.36 | 0 | overfit | 5a151cd |
| 9a8685528a96 | abl_ntrain1e6 | midori64 | 5 | 0x00000000,0x0000000a | pair | 1 | 10 | 0.4996 | 0.4996 | 0.4998 | -0.09 | 0 | overfit | 5a151cd |
| ddf373b2ef08 | abl_ntrain1e6 | midori64 | 5 | 0x00000000,0x0000000a | pair | 2 | 10 | 0.5006 | 0.5004 | 0.5009 | 1.65 | 0 | overfit | 5a151cd |
| ef3edb9b3034 | rep_diff | midori64 | 5 | 0x00000000,0x0000000a | diff | 0 | 10 | 0.5118 | 0.5118 | 0.5195 | 44.4 | 1 | — | 23b6fa2 |
| 8deedaa51bbc | rep_diff | midori64 | 5 | 0x00000000,0x0000000a | diff | 1 | 10 | 0.5114 | 0.5113 | 0.5183 | 45.97 | 1 | — | 00643dd |
| 674ca1c053a5 | rep_diff | midori64 | 5 | 0x00000000,0x0000000a | diff | 2 | 10 | 0.5116 | 0.5116 | 0.5190 | 44.82 | 1 | — | 609ecbb |
| 714974201001 | rep_diff | midori64 | 5 | 0x00000000,0x0000000a | diff | 3 | 10 | 0.5120 | 0.5121 | 0.5195 | 46.42 | 1 | — | 609ecbb |
| 939a30ebfd69 | rep_diff | midori64 | 5 | 0x00000000,0x0000000a | diff | 4 | 10 | 0.5113 | 0.5113 | 0.5189 | 45.04 | 1 | — | 609ecbb |
| d8158224d7a6 | rep_diff | midori64 | 4 | 0x00000000,0x0000000a | diff | 0 | 10 | 0.8703 | 0.8703 | 0.9503 | 649.24 | 1 | — | 609ecbb |
| 9caa9eb85733 | rep_diff | midori64 | 4 | 0x00000000,0x0000000a | diff | 1 | 10 | 0.8699 | 0.8699 | 0.9499 | 552.07 | 1 | — | 609ecbb |
| 58e8eab1c54a | rep_diff | midori64 | 4 | 0x00000000,0x0000000a | diff | 2 | 10 | 0.8706 | 0.8706 | 0.9505 | 649.37 | 1 | — | 609ecbb |
| 059a85908708 | liu_delta_confirm | midori64 | 5 | 0x00000000,0x00000002 | pair | 5 | 10 | 0.4999 | 0.4996 | 0.4996 | -0.56 | 0 | chance | 609ecbb |
| 5de13950f265 | liu_delta_confirm | midori64 | 5 | 0x00000000,0x00000002 | pair | 6 | 10 | 0.5004 | 0.5004 | 0.5002 | -0.25 | 0 | chance | 609ecbb |
| 1493c8c0ac06 | liu_delta_confirm | midori64 | 5 | 0x00000000,0x00000002 | pair | 7 | 10 | 0.5000 | 0.5000 | 0.4995 | -0.51 | 0 | constant | 609ecbb |
| 1233ee476eb0 | liu_delta_confirm | midori64 | 5 | 0x00000000,0x00000002 | pair | 8 | 10 | 0.5000 | 0.5000 | 0.5006 | 0.37 | 0 | chance | 609ecbb |
| fcfea2976d11 | liu_delta_confirm | midori64 | 5 | 0x00000000,0x00000002 | pair | 9 | 10 | 0.5005 | 0.5005 | 0.5007 | 2.06 | 0 | chance | 609ecbb |
| 6f5d44ddf17e | long_stream40 | midori64 | 5 | 0x00000000,0x0000000a | pair | 0 | 10 | 0.5121 | 0.5121 | 0.5192 | 40.31 | 1 | — | 609ecbb |
| aaa9818aaaea | long_stream40 | midori64 | 5 | 0x00000000,0x0000000a | pair | 1 | 10 | 0.5089 | 0.5088 | 0.5156 | 35.33 | 1 | — | 609ecbb |
| a3fff00e4036 | long_stream40 | midori64 | 5 | 0x00000000,0x0000000a | pair | 2 | 10 | 0.5113 | 0.5112 | 0.5187 | 39.36 | 1 | — | 609ecbb |
| ecd78e3abd10 | opt_dl_depth1 | midori64 | 5 | 0x00000000,0x00000002 | pair | 0 | 1 | 0.4995 | 0.4995 | 0.4992 | -1.32 | 0 | chance | 609ecbb |
| 371c762dc701 | opt_dl_depth1 | midori64 | 5 | 0x00000000,0x00000002 | pair | 1 | 1 | 0.4997 | 0.4998 | 0.4999 | -0.18 | 0 | chance | 609ecbb |
| d9fb8e93e67e | opt_dl_depth1 | midori64 | 5 | 0x00000000,0x00000002 | pair | 2 | 1 | 0.5006 | 0.5000 | 0.5000 | 0.05 | 0 | constant | 609ecbb |
| 3cdde59af516 | opt_dl_stream40 | midori64 | 5 | 0x00000000,0x00000002 | pair | 0 | 10 | 0.5000 | 0.5000 | 0.4997 | 0.26 | 0 | constant | 609ecbb |
| c0534bce6f95 | opt_dl_stream40 | midori64 | 5 | 0x00000000,0x00000002 | pair | 1 | 10 | 0.5002 | 0.5002 | 0.5005 | 0.84 | 0 | chance | 079386a |
| ba5836b6a231 | opt_dl_stream40 | midori64 | 5 | 0x00000000,0x00000002 | pair | 2 | 10 | 0.5007 | 0.5002 | 0.4995 | -1.13 | 0 | chance | eb0c138 |
| 6d58cf6430c5 | opt_prince_depth1 | prince | 5 | 0x00000001,0x00000000 | pair | 0 | 1 | 0.4996 | 0.4996 | 0.4993 | -1.07 | 0 | chance | 37fbd87 |
| 6169582d37a5 | layout_swap | midori64 | 5 | 0x00000000,0x0000000a | pair_swap | 0 | 1 | 0.5116 | 0.5116 | 0.5193 | 41.52 | 1 | — | 5130118 |
| b141ecf534c5 | layout_swap | midori64 | 5 | 0x00000000,0x0000000a | pair_swap | 1 | 1 | 0.5103 | 0.5103 | 0.5174 | 43.89 | 1 | — | 5b08b5d |
| 73e06dbd7644 | layout_swap | midori64 | 5 | 0x00000000,0x0000000a | pair_swap | 2 | 1 | 0.5107 | 0.5106 | 0.5184 | 40.58 | 1 | — | 533f07f |
| 1608caa23e7d | opt_prince_depth1 | prince | 5 | 0x00000001,0x00000000 | pair | 1 | 1 | 0.4999 | 0.5000 | 0.4992 | -1.13 | 0 | chance | 5130118 |
| cb8cd3bdba8f | layout_swap | midori64 | 5 | 0x00000000,0x0000000a | pair_swap | 0 | 10 | 0.5098 | 0.5098 | 0.5169 | 36.27 | 1 | — | 533f07f |
| 53b8dc8f00a9 | opt_prince_depth1 | prince | 5 | 0x00000001,0x00000000 | pair | 2 | 1 | 0.5006 | 0.5000 | 0.4996 | -0.41 | 0 | constant | 65389a2 |
| bed0c1128f22 | opt_prince_lowlr40 | prince | 5 | 0x00000001,0x00000000 | pair | 0 | 10 | 0.5001 | 0.5001 | 0.4996 | -0.59 | 0 | chance | 65389a2 |
| 653da764f3d1 | opt_prince_lowlr40 | prince | 5 | 0x00000001,0x00000000 | pair | 1 | 10 | 0.5003 | 0.5004 | 0.5004 | 0.33 | 0 | chance | 59c26d6 |
| 42fba76d9800 | opt_prince_lowlr40 | prince | 5 | 0x00000001,0x00000000 | pair | 2 | 10 | 0.4995 | 0.4996 | 0.4997 | -0.26 | 0 | chance | 2c17a44 |
| 6084b4ac4b7d | yan_delta | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 0 | 10 | 0.5203 | 0.5203 | 0.5266 | 83.77 | 1 | — | b6deef0 |
| 71f209594aad | yan_delta | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 1 | 10 | 0.5190 | 0.5190 | 0.5256 | 83.13 | 1 | — | da459f2 |
| d9fb64a53bb6 | yan_delta | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 2 | 10 | 0.5205 | 0.5202 | 0.5261 | 84.34 | 1 | — | da459f2 |
| e7647a703ed5 | layout_x13 | midori64 | 5 | 0x00000000,0x0000000a | pair_x13 | 0 | 10 | 0.5063 | 0.5063 | 0.5097 | 20.08 | 1 | — | 5ae1aba |
| e4494db47e91 | layout_x13 | midori64 | 5 | 0x00000000,0x0000000a | pair_x13 | 1 | 10 | 0.5107 | 0.5106 | 0.5180 | 43.87 | 1 | — | 9435fea |
| f5566b6d3371 | layout_x13 | midori64 | 5 | 0x00000000,0x0000000a | pair_x13 | 2 | 10 | 0.5094 | 0.5092 | 0.5156 | 36.01 | 1 | — | d901d80 |
| e9455f22d425 | yan_delta_confirm | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 3 | 10 | 0.5194 | 0.5196 | 0.5260 | 83.49 | 1 | — | fc4d1d2 |
| 0c10456aef5c | liu_delta_diff | midori64 | 5 | 0x00000000,0x00000002 | diff | 0 | 10 | 0.5009 | 0.5009 | 0.5014 | 2.65 | 0 | chance | 3d93239 |
| 80dd5c3008ca | yan_delta_confirm | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 4 | 10 | 0.5203 | 0.5199 | 0.5257 | 82.03 | 1 | — | 2cdcc47 |
| 4b8e662ffdad | liu_delta_diff | midori64 | 5 | 0x00000000,0x00000002 | diff | 1 | 10 | 0.5118 | 0.5118 | 0.5195 | 38.63 | 1 | — | 2cdcc47 |
| 46f6a158c7c8 | yan_delta_confirm | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 5 | 10 | 0.5193 | 0.5196 | 0.5260 | 84.29 | 1 | — | 2cdcc47 |
| 577b6465e32d | liu_delta_diff | midori64 | 5 | 0x00000000,0x00000002 | diff | 2 | 10 | 0.5121 | 0.5120 | 0.5192 | 39.59 | 1 | — | 2cdcc47 |
| 7a38807657ce | yan_delta_confirm | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 6 | 10 | 0.5200 | 0.5201 | 0.5267 | 84.51 | 1 | — | 66e5303 |
| f8abf799b046 | ckpt_main_rerun | midori64 | 5 | 0x00000000,0x0000000a | pair | 0 | 10 | 0.5111 | 0.5111 | 0.5180 | 39.94 | 1 | — | e3dcbb6 |
| 324a38278e51 | ckpt_main_rerun | midori64 | 5 | 0x00000000,0x0000000a | pair | 2 | 10 | 0.5110 | 0.5110 | 0.5182 | 42.81 | 1 | — | 60001d7 |
| 9234e6e393a9 | grid_pairdiff | midori64 | 5 | 0x00000000,0x0000000a | pair_diff | 0 | 10 | 0.5107 | 0.5107 | 0.5181 | 41.84 | 1 | — | 60001d7 |
| 9be1c5a2628b | grid_pairdiff | midori64 | 5 | 0x00000000,0x0000000a | pair_diff | 1 | 10 | 0.5108 | 0.5108 | 0.5179 | 41.79 | 1 | — | 60001d7 |
| 4d9997d31145 | grid_pairdiff | midori64 | 5 | 0x00000000,0x0000000a | pair_diff | 2 | 10 | 0.5102 | 0.5103 | 0.5184 | 45.82 | 1 | — | 60001d7 |
| bcb3b2c07738 | asym_2_1 | prince | 5 | 0x00000001,0x00000000 | pair | 3 | 10 | 0.4999 | 0.5003 | 0.5007 | 0.38 | 0 | chance | 60001d7 |
| 104dd78a6f6b | asym_2_1 | prince | 5 | 0x00000001,0x00000000 | pair | 4 | 10 | 0.5007 | 0.5000 | 0.5002 | -0.53 | 0 | constant | 60001d7 |
| 249d10fa8a98 | grid_lowlr40 | midori64 | 5 | 0x00000000,0x0000000a | pair | 0 | 10 | 0.5099 | 0.5099 | 0.5161 | 38.12 | 1 | — | 60001d7 |
| d2fd32134b14 | grid_lowlr40 | midori64 | 5 | 0x00000000,0x0000000a | pair | 1 | 10 | 0.5088 | 0.5088 | 0.5144 | 36.61 | 1 | — | 60001d7 |
| 15b45b136bca | grid_lowlr40 | midori64 | 5 | 0x00000000,0x0000000a | pair | 2 | 10 | 0.5101 | 0.5101 | 0.5168 | 41.58 | 1 | — | 60001d7 |
| d5aa2ea981a5 | grid_stream40 | prince | 5 | 0x00000001,0x00000000 | pair | 0 | 10 | 0.5002 | 0.5002 | 0.5005 | 1.41 | 0 | chance | 60001d7 |
| cfa939cec789 | grid_stream40 | prince | 5 | 0x00000001,0x00000000 | pair | 1 | 10 | 0.5003 | 0.5003 | 0.5004 | 0.83 | 0 | chance | 60001d7 |
| 8991af9bc58c | grid_stream40 | prince | 5 | 0x00000001,0x00000000 | pair | 2 | 10 | 0.5006 | 0.5000 | 0.5000 | -0.15 | 0 | constant | 60001d7 |
| dc7f758640ae | yan_delta_confirm | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 7 | 10 | 0.5191 | 0.5191 | 0.5252 | 83.51 | 1 | — | 60001d7 |
| bb89f3e6112a | yan_delta_confirm | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 8 | 10 | 0.5202 | 0.5202 | 0.5267 | 84.31 | 1 | — | c6732f0 |
| 599bccda582a | yan_delta_confirm | midori64 | 5 | 0x000a0000,0x0a00a000 | pair | 9 | 10 | 0.5201 | 0.5201 | 0.5273 | 83.86 | 1 | — | c6732f0 |
| d3ac7d9cf3a9 | symmetric | prince | 4 | 0x00000001,0x00000000 | pair | 3 | 10 | 0.5372 | 0.5374 | 0.5555 | 127.82 | 1 | — | c6732f0 |
| 2d996514a689 | symmetric | prince | 4 | 0x00000001,0x00000000 | pair | 4 | 10 | 0.5377 | 0.5375 | 0.5571 | 131.17 | 1 | — | c6732f0 |
| 09278cb2a4ab | ckpt_main_rerun | midori64 | 5 | 0x00000000,0x0000000a | pair | 3 | 10 | 0.5117 | 0.5119 | 0.5197 | 47.42 | 1 | — | c6732f0 |
| 78adfcb7c811 | grid_lowlr40 | prince | 4 | 0x00000001,0x00000000 | pair | 0 | 10 | 0.5306 | 0.5307 | 0.5457 | 110.76 | 1 | — | c6732f0 |
| 135416f5a222 | grid_lowlr40 | prince | 4 | 0x00000001,0x00000000 | pair | 1 | 10 | 0.5303 | 0.5303 | 0.5460 | 113.45 | 1 | — | c6732f0 |
| 0e0ec03cf9ce | grid_lowlr40 | prince | 4 | 0x00000001,0x00000000 | pair | 2 | 10 | 0.5322 | 0.5320 | 0.5472 | 113.67 | 1 | — | c6732f0 |
| 1b7fb1fdb7cb | grid_depth1 | prince | 4 | 0x00000001,0x00000000 | pair | 0 | 1 | 0.5367 | 0.5367 | 0.5553 | 127.37 | 1 | — | c6732f0 |
| a54ebf29e15a | grid_depth1 | prince | 4 | 0x00000001,0x00000000 | pair | 1 | 1 | 0.5375 | 0.5375 | 0.5566 | 129.38 | 1 | — | c6732f0 |
| 7d268eca60cc | grid_depth1 | prince | 4 | 0x00000001,0x00000000 | pair | 2 | 1 | 0.5382 | 0.5380 | 0.5558 | 126.88 | 1 | — | c6732f0 |
| 2b3b59cbfd0a | grid_diff | prince | 5 | 0x00000001,0x00000000 | diff | 0 | 10 | 0.5001 | 0.5000 | 0.5003 | 0.21 | 0 | chance | c6732f0 |
| 1bc123f3d9aa | grid_diff | prince | 5 | 0x00000001,0x00000000 | diff | 1 | 10 | 0.5000 | 0.4999 | 0.5001 | -0.5 | 0 | chance | c6732f0 |
| c57da901e262 | grid_diff | prince | 5 | 0x00000001,0x00000000 | diff | 2 | 10 | 0.5002 | 0.5005 | 0.5005 | 0.66 | 0 | chance | c6732f0 |
| edb67957fa81 | grid_diff | prince | 4 | 0x00000001,0x00000000 | diff | 0 | 10 | 0.5382 | 0.5382 | 0.5568 | 127.56 | 1 | — | c6732f0 |
| 5f73da4e93a3 | grid_diff | prince | 4 | 0x00000001,0x00000000 | diff | 1 | 10 | 0.5375 | 0.5375 | 0.5560 | 128.73 | 1 | — | c6732f0 |
| 5c502c0453fc | grid_diff | prince | 4 | 0x00000001,0x00000000 | diff | 2 | 10 | 0.5385 | 0.5383 | 0.5572 | 129.21 | 1 | — | c6732f0 |
| 7766bcfff571 | grid_pairdiff | prince | 5 | 0x00000001,0x00000000 | pair_diff | 0 | 10 | 0.4997 | 0.4997 | 0.4998 | -0.51 | 0 | chance | c6732f0 |
| 0e74160e5e6b | grid_pairdiff | prince | 5 | 0x00000001,0x00000000 | pair_diff | 1 | 10 | 0.4997 | 0.4996 | 0.4994 | -0.75 | 0 | chance | c6732f0 |
| 065813901ace | grid_pairdiff | prince | 5 | 0x00000001,0x00000000 | pair_diff | 2 | 10 | 0.5006 | 0.5000 | 0.5002 | 0.87 | 0 | constant | c6732f0 |
| 15ad2a70d825 | grid_pairdiff | prince | 4 | 0x00000001,0x00000000 | pair_diff | 0 | 10 | 0.5379 | 0.5379 | 0.5566 | 128.31 | 1 | — | c6732f0 |
| 9527629b9fc4 | grid_pairdiff | prince | 4 | 0x00000001,0x00000000 | pair_diff | 1 | 10 | 0.5379 | 0.5379 | 0.5571 | 129.12 | 1 | — | c6732f0 |
| befdc74631de | grid_pairdiff | prince | 4 | 0x00000001,0x00000000 | pair_diff | 2 | 10 | 0.5383 | 0.5381 | 0.5571 | 129.57 | 1 | — | c6732f0 |
| 42f102d24912 | grid_stream40 | prince | 4 | 0x00000001,0x00000000 | pair | 0 | 10 | 0.5424 | 0.5424 | 0.5631 | 136.1 | 1 | — | c6732f0 |
| e1ec202c5066 | grid_stream40 | prince | 4 | 0x00000001,0x00000000 | pair | 1 | 10 | 0.5420 | 0.5420 | 0.5625 | 137.31 | 1 | — | c6732f0 |
| cca55b65876c | grid_stream40 | prince | 4 | 0x00000001,0x00000000 | pair | 2 | 10 | 0.5433 | 0.5431 | 0.5643 | 139.23 | 1 | — | c6732f0 |
| cd82a6efe913 | grid_stream40 | midori64 | 4 | 0x00000000,0x0000000a | pair | 0 | 10 | 0.8743 | 0.8743 | 0.9528 | 638.82 | 1 | — | c6732f0 |
| 43340e23a00b | grid_stream40 | midori64 | 4 | 0x00000000,0x0000000a | pair | 1 | 10 | 0.8734 | 0.8734 | 0.9521 | 698.95 | 1 | — | 088ccae |
| 12e368ac1436 | grid_stream40 | midori64 | 4 | 0x00000000,0x0000000a | pair | 2 | 10 | 0.8740 | 0.8740 | 0.9528 | 679.74 | 1 | — | 088ccae |
| ff27da833db2 | grid_lowlr40 | midori64 | 4 | 0x00000000,0x0000000a | pair | 0 | 10 | 0.8679 | 0.8679 | 0.9487 | 679.32 | 1 | — | 088ccae |
| 0be263e241e2 | grid_lowlr40 | midori64 | 4 | 0x00000000,0x0000000a | pair | 1 | 10 | 0.8660 | 0.8660 | 0.9472 | 687.47 | 1 | — | 088ccae |
| 3dd9397a11ce | grid_lowlr40 | midori64 | 4 | 0x00000000,0x0000000a | pair | 2 | 10 | 0.8674 | 0.8675 | 0.9484 | 681.35 | 1 | — | 088ccae |

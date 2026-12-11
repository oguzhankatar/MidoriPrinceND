# Run summary

## midori64 r=4 delta=0x00000000,0x00000002 rep=pair n_train=10000000 epochs=20 depth=10 tag=liu_delta

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 98584dff8ecb | 0 | 50fe6d40 | False | 0.8720 [0.8714, 0.8727] | 0.9500 [0.9497, 0.9504] | 0.8723 | 0.9499 | results_v2/results.jsonl#L11 |
| 44f43ba25cd5 | 1 | 26e827ce | False | 0.8715 [0.8709, 0.8722] | 0.9494 [0.9490, 0.9498] | 0.8715 | 0.9494 | results_v2/results.jsonl#L12 |
| b6401ed86240 | 2 | fc9bae5e | False | 0.8716 [0.8709, 0.8723] | 0.9498 [0.9494, 0.9502] | 0.8711 | 0.9493 | results_v2/results.jsonl#L13 |

- **own-test accuracy** across 3 clean runs: mean 0.8717, SD 0.0003, t-95% CI [0.8710, 0.8724], range [0.8715, 0.8720]
- **own-test AUC** across 3 clean runs: mean 0.9497, SD 0.0003, t-95% CI [0.9489, 0.9506], range [0.9494, 0.9500]
- **common-test accuracy** across 3 clean runs: mean 0.8716, SD 0.0006, t-95% CI [0.8701, 0.8731], range [0.8711, 0.8723]
- **common-test AUC** across 3 clean runs: mean 0.9496, SD 0.0003, t-95% CI [0.9487, 0.9504], range [0.9493, 0.9499]
- one-sided t-test, mean own-test accuracy > 0.5: t = 2406.16, p = 8.64e-08 (df = 2)

## midori64 r=4 delta=0x00000000,0x00000002 rep=pair_diff n_train=10000000 epochs=20 depth=10 tag=liu_delta_rep

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| a5639483162b | 0 | fc9bae5e | False | 0.8715 [0.8709, 0.8722] | 0.9498 [0.9494, 0.9502] | 0.8719 | 0.9498 | results_v2/results.jsonl#L14 |
| 21975c2cf468 | 1 | fc9bae5e | False | 0.8719 [0.8712, 0.8726] | 0.9497 [0.9494, 0.9501] | 0.8720 | 0.9498 | results_v2/results.jsonl#L15 |
| e17ccc829e85 | 2 | fc9bae5e | False | 0.8720 [0.8714, 0.8727] | 0.9501 [0.9497, 0.9504] | 0.8713 | 0.9496 | results_v2/results.jsonl#L16 |

- **own-test accuracy** across 3 clean runs: mean 0.8718, SD 0.0003, t-95% CI [0.8712, 0.8725], range [0.8715, 0.8720]
- **own-test AUC** across 3 clean runs: mean 0.9499, SD 0.0002, t-95% CI [0.9494, 0.9503], range [0.9497, 0.9501]
- **common-test accuracy** across 3 clean runs: mean 0.8717, SD 0.0004, t-95% CI [0.8708, 0.8727], range [0.8713, 0.8720]
- **common-test AUC** across 3 clean runs: mean 0.9498, SD 0.0001, t-95% CI [0.9494, 0.9501], range [0.9496, 0.9498]
- one-sided t-test, mean own-test accuracy > 0.5: t = 2479.51, p = 8.13e-08 (df = 2)

## midori64 r=4 delta=0x00000000,0x0000000a rep=diff n_train=10000000 epochs=20 depth=10 tag=rep_diff

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| d8158224d7a6 | 0 | 609ecbba | False | 0.8703 [0.8697, 0.8710] | 0.9503 [0.9499, 0.9507] | 0.8698 | 0.9500 | results_v2/results.jsonl#L58 |
| 9caa9eb85733 | 1 | 609ecbba | False | 0.8699 [0.8692, 0.8705] | 0.9499 [0.9495, 0.9503] | 0.8699 | 0.9501 | results_v2/results.jsonl#L59 |
| 58e8eab1c54a | 2 | 609ecbba | False | 0.8706 [0.8699, 0.8713] | 0.9505 [0.9502, 0.9509] | 0.8703 | 0.9501 | results_v2/results.jsonl#L60 |

- **own-test accuracy** across 3 clean runs: mean 0.8703, SD 0.0004, t-95% CI [0.8694, 0.8712], range [0.8699, 0.8706]
- **own-test AUC** across 3 clean runs: mean 0.9502, SD 0.0003, t-95% CI [0.9495, 0.9510], range [0.9499, 0.9505]
- **common-test accuracy** across 3 clean runs: mean 0.8700, SD 0.0003, t-95% CI [0.8693, 0.8706], range [0.8698, 0.8703]
- **common-test AUC** across 3 clean runs: mean 0.9501, SD 0.0000, t-95% CI [0.9499, 0.9502], range [0.9500, 0.9501]
- one-sided t-test, mean own-test accuracy > 0.5: t = 1782.81, p = 1.57e-07 (df = 2)

## midori64 r=4 delta=0x00000000,0x0000000a rep=pair n_train=10000000 epochs=20 depth=1 tag=abl_depth1

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 867fe4f4266c | 0 | 5a151cd1 | False | 0.8669 [0.8663, 0.8676] | 0.9480 [0.9476, 0.9484] | 0.8664 | 0.9477 | results_v2/results.jsonl#L47 |
| f45c3549e252 | 1 | 5a151cd1 | False | 0.8660 [0.8653, 0.8666] | 0.9474 [0.9470, 0.9478] | 0.8660 | 0.9476 | results_v2/results.jsonl#L48 |
| 8f71f0a7a051 | 2 | 5a151cd1 | False | 0.8662 [0.8655, 0.8669] | 0.9478 [0.9474, 0.9482] | 0.8661 | 0.9474 | results_v2/results.jsonl#L49 |

- **own-test accuracy** across 3 clean runs: mean 0.8664, SD 0.0005, t-95% CI [0.8651, 0.8676], range [0.8660, 0.8669]
- **own-test AUC** across 3 clean runs: mean 0.9477, SD 0.0003, t-95% CI [0.9470, 0.9484], range [0.9474, 0.9480]
- **common-test accuracy** across 3 clean runs: mean 0.8662, SD 0.0002, t-95% CI [0.8656, 0.8667], range [0.8660, 0.8664]
- **common-test AUC** across 3 clean runs: mean 0.9476, SD 0.0001, t-95% CI [0.9472, 0.9479], range [0.9474, 0.9477]
- one-sided t-test, mean own-test accuracy > 0.5: t = 1229.43, p = 3.31e-07 (df = 2)

## midori64 r=4 delta=0x00000000,0x0000000a rep=pair n_train=10000000 epochs=20 depth=10 tag=main

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| d817e57f25e8 | 0 | 21eb04a0 | False | 0.8707 [0.8701, 0.8714] | 0.9507 [0.9503, 0.9511] | 0.8704 | 0.9503 | results_v2/results.jsonl#L6 |
| 76823cba3592 | 1 | 50fe6d40 | False | 0.8695 [0.8689, 0.8702] | 0.9497 [0.9493, 0.9500] | 0.8699 | 0.9499 | results_v2/results.jsonl#L7 |
| 6c32ef4257ca | 2 | 50fe6d40 | False | 0.8693 [0.8686, 0.8700] | 0.9498 [0.9494, 0.9501] | 0.8687 | 0.9494 | results_v2/results.jsonl#L8 |
| bf17abeb10c0 | 3 | 50fe6d40 | False | 0.8684 [0.8678, 0.8691] | 0.9491 [0.9487, 0.9494] | 0.8688 | 0.9494 | results_v2/results.jsonl#L9 |
| 198d21566c20 | 4 | 50fe6d40 | False | 0.8713 [0.8706, 0.8719] | 0.9509 [0.9505, 0.9512] | 0.8706 | 0.9504 | results_v2/results.jsonl#L10 |

- **own-test accuracy** across 5 clean runs: mean 0.8699, SD 0.0011, t-95% CI [0.8684, 0.8713], range [0.8684, 0.8713]
- **own-test AUC** across 5 clean runs: mean 0.9500, SD 0.0008, t-95% CI [0.9491, 0.9509], range [0.9491, 0.9509]
- **common-test accuracy** across 5 clean runs: mean 0.8697, SD 0.0009, t-95% CI [0.8686, 0.8708], range [0.8687, 0.8706]
- **common-test AUC** across 5 clean runs: mean 0.9499, SD 0.0005, t-95% CI [0.9493, 0.9505], range [0.9494, 0.9504]
- one-sided t-test, mean own-test accuracy > 0.5: t = 725.50, p = 1.08e-11 (df = 4)

## midori64 r=4 delta=0x00000000,0x0000000a rep=pair_diff n_train=10000000 epochs=20 depth=10 tag=rep_pairdiff

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| af25c087b9a0 | 0 | fc9bae5e | False | 0.8709 [0.8702, 0.8715] | 0.9507 [0.9504, 0.9511] | 0.8708 | 0.9505 | results_v2/results.jsonl#L17 |
| e5e47228ccba | 1 | fc9bae5e | False | 0.8704 [0.8698, 0.8711] | 0.9503 [0.9499, 0.9507] | 0.8706 | 0.9504 | results_v2/results.jsonl#L18 |
| 83143e226425 | 2 | fc9bae5e | False | 0.8704 [0.8698, 0.8711] | 0.9505 [0.9501, 0.9508] | 0.8703 | 0.9501 | results_v2/results.jsonl#L19 |

- **own-test accuracy** across 3 clean runs: mean 0.8706, SD 0.0002, t-95% CI [0.8700, 0.8712], range [0.8704, 0.8709]
- **own-test AUC** across 3 clean runs: mean 0.9505, SD 0.0002, t-95% CI [0.9499, 0.9510], range [0.9503, 0.9507]
- **common-test accuracy** across 3 clean runs: mean 0.8706, SD 0.0002, t-95% CI [0.8700, 0.8711], range [0.8703, 0.8708]
- **common-test AUC** across 3 clean runs: mean 0.9503, SD 0.0002, t-95% CI [0.9498, 0.9508], range [0.9501, 0.9505]
- one-sided t-test, mean own-test accuracy > 0.5: t = 2633.89, p = 7.21e-08 (df = 2)

## midori64 r=5 delta=0x00000000,0x00000002 rep=pair n_train=10000000 epochs=20 depth=1 tag=opt_dl_depth1

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| ecd78e3abd10 | 0 | 609ecbba | False | 0.4995 [0.4985, 0.5005] | 0.4992 [0.4981, 0.5003] | 0.5000 | 0.4999 | results_v2/results.jsonl#L69 |
| 371c762dc701 | 1 | 609ecbba | False | 0.4997 [0.4987, 0.5007] | 0.4999 [0.4988, 0.5011] | 0.4994 | 0.4993 | results_v2/results.jsonl#L70 |
| d9fb8e93e67e | 2 | 609ecbba | False | 0.5006 [0.4996, 0.5016] | 0.5000 [0.4989, 0.5011] | 0.4999 | 0.5000 | results_v2/results.jsonl#L71 |

- **own-test accuracy** across 3 clean runs: mean 0.4999, SD 0.0006, t-95% CI [0.4985, 0.5014], range [0.4995, 0.5006]
- **own-test AUC** across 3 clean runs: mean 0.4997, SD 0.0004, t-95% CI [0.4986, 0.5008], range [0.4992, 0.5000]
- **common-test accuracy** across 3 clean runs: mean 0.4998, SD 0.0003, t-95% CI [0.4990, 0.5005], range [0.4994, 0.5000]
- **common-test AUC** across 3 clean runs: mean 0.4997, SD 0.0004, t-95% CI [0.4988, 0.5006], range [0.4993, 0.5000]
- one-sided t-test, mean own-test accuracy > 0.5: t = -0.17, p = 5.60e-01 (df = 2)

## midori64 r=5 delta=0x00000000,0x00000002 rep=pair n_train=10000000 epochs=20 depth=10 tag=liu_delta

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| f27df5d70e80 | 0 | 01eccc00 | False | 0.5000 [0.4991, 0.5010] | 0.4995 [0.4984, 0.5006] | 0.5001 | 0.5000 | results_v2/results.jsonl#L33 |
| ad9b1630b102 | 1 | eaf87eb8 | False | 0.4999 [0.4989, 0.5008] | 0.5014 [0.5004, 0.5025] | 0.5001 | 0.4998 | results_v2/results.jsonl#L34 |
| c32ad7ece556 | 2 | eaf87eb8 | False | 0.5005 [0.4995, 0.5015] | 0.5002 [0.4991, 0.5013] | 0.4997 | 0.5010 | results_v2/results.jsonl#L35 |
| 896c418cb53d | 3 | eaf87eb8 | False | 0.5002 [0.4992, 0.5012] | 0.5011 [0.5000, 0.5023] | 0.5002 | 0.5003 | results_v2/results.jsonl#L36 |
| 027781c24eef | 4 | eaf87eb8 | False | 0.5007 [0.4998, 0.5017] | 0.5000 [0.4989, 0.5011] | 0.4999 | 0.4995 | results_v2/results.jsonl#L37 |

- **own-test accuracy** across 5 clean runs: mean 0.5003, SD 0.0003, t-95% CI [0.4998, 0.5007], range [0.4999, 0.5007]
- **own-test AUC** across 5 clean runs: mean 0.5005, SD 0.0008, t-95% CI [0.4995, 0.5014], range [0.4995, 0.5014]
- **common-test accuracy** across 5 clean runs: mean 0.5000, SD 0.0002, t-95% CI [0.4997, 0.5003], range [0.4997, 0.5002]
- **common-test AUC** across 5 clean runs: mean 0.5001, SD 0.0006, t-95% CI [0.4994, 0.5008], range [0.4995, 0.5010]
- one-sided t-test, mean own-test accuracy > 0.5: t = 1.69, p = 8.27e-02 (df = 4)

## midori64 r=5 delta=0x00000000,0x00000002 rep=pair n_train=10000000 epochs=20 depth=10 tag=liu_delta_confirm

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 059a85908708 | 5 | 609ecbba | False | 0.4999 [0.4990, 0.5009] | 0.4996 [0.4985, 0.5007] | 0.5003 | 0.4998 | results_v2/results.jsonl#L61 |
| 5de13950f265 | 6 | 609ecbba | False | 0.5004 [0.4995, 0.5014] | 0.5002 [0.4990, 0.5013] | 0.5000 | 0.4998 | results_v2/results.jsonl#L62 |
| 1493c8c0ac06 | 7 | 609ecbba | False | 0.5000 [0.4990, 0.5010] | 0.4995 [0.4984, 0.5006] | 0.5001 | 0.4998 | results_v2/results.jsonl#L63 |
| 1233ee476eb0 | 8 | 609ecbba | False | 0.5000 [0.4990, 0.5010] | 0.5006 [0.4995, 0.5018] | 0.4994 | 0.5002 | results_v2/results.jsonl#L64 |
| fcfea2976d11 | 9 | 609ecbba | False | 0.5005 [0.4995, 0.5015] | 0.5007 [0.4996, 0.5018] | 0.4994 | 0.4993 | results_v2/results.jsonl#L65 |

- **own-test accuracy** across 5 clean runs: mean 0.5002, SD 0.0003, t-95% CI [0.4998, 0.5005], range [0.4999, 0.5005]
- **own-test AUC** across 5 clean runs: mean 0.5001, SD 0.0006, t-95% CI [0.4994, 0.5008], range [0.4995, 0.5007]
- **common-test accuracy** across 5 clean runs: mean 0.4999, SD 0.0004, t-95% CI [0.4993, 0.5004], range [0.4994, 0.5003]
- **common-test AUC** across 5 clean runs: mean 0.4998, SD 0.0003, t-95% CI [0.4994, 0.5002], range [0.4993, 0.5002]
- one-sided t-test, mean own-test accuracy > 0.5: t = 1.49, p = 1.05e-01 (df = 4)

## midori64 r=5 delta=0x00000000,0x00000002 rep=pair n_train=400000000 epochs=40 depth=10 tag=opt_dl_stream40

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 3cdde59af516 | 0 | 609ecbba | False | 0.5000 [0.4991, 0.5010] | 0.4997 [0.4989, 0.5006] | 0.5001 | 0.4996 | results_v2/results.jsonl#L72 |
| c0534bce6f95 | 1 | 079386ab | False | 0.5002 [0.4992, 0.5011] | 0.5005 [0.4994, 0.5016] | 0.4998 | 0.4995 | results_v2/results.jsonl#L73 |
| ba5836b6a231 | 2 | eb0c138a | False | 0.5007 [0.4998, 0.5017] | 0.4995 [0.4984, 0.5007] | 0.4997 | 0.4994 | results_v2/results.jsonl#L74 |

- **own-test accuracy** across 3 clean runs: mean 0.5003, SD 0.0004, t-95% CI [0.4994, 0.5013], range [0.5000, 0.5007]
- **own-test AUC** across 3 clean runs: mean 0.4999, SD 0.0005, t-95% CI [0.4986, 0.5012], range [0.4995, 0.5005]
- **common-test accuracy** across 3 clean runs: mean 0.4999, SD 0.0002, t-95% CI [0.4993, 0.5005], range [0.4997, 0.5001]
- **common-test AUC** across 3 clean runs: mean 0.4995, SD 0.0001, t-95% CI [0.4992, 0.4999], range [0.4994, 0.4996]
- one-sided t-test, mean own-test accuracy > 0.5: t = 1.42, p = 1.46e-01 (df = 2)

## midori64 r=5 delta=0x00000000,0x0000000a rep=diff n_train=10000000 epochs=20 depth=10 tag=rep_diff

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| ef3edb9b3034 | 0 | 23b6fa2a | False | 0.5118 [0.5109, 0.5128] | 0.5195 [0.5184, 0.5206] | 0.5114 | 0.5192 | results_v2/results.jsonl#L53 |
| 8deedaa51bbc | 1 | 00643ddb | False | 0.5114 [0.5104, 0.5123] | 0.5183 [0.5171, 0.5194] | 0.5115 | 0.5187 | results_v2/results.jsonl#L54 |
| 674ca1c053a5 | 2 | 609ecbba | False | 0.5116 [0.5107, 0.5126] | 0.5190 [0.5179, 0.5202] | 0.5111 | 0.5191 | results_v2/results.jsonl#L55 |
| 714974201001 | 3 | 609ecbba | False | 0.5120 [0.5111, 0.5130] | 0.5195 [0.5184, 0.5207] | 0.5111 | 0.5186 | results_v2/results.jsonl#L56 |
| 939a30ebfd69 | 4 | 609ecbba | False | 0.5113 [0.5104, 0.5123] | 0.5189 [0.5177, 0.5200] | 0.5118 | 0.5194 | results_v2/results.jsonl#L57 |

- **own-test accuracy** across 5 clean runs: mean 0.5116, SD 0.0003, t-95% CI [0.5113, 0.5120], range [0.5113, 0.5120]
- **own-test AUC** across 5 clean runs: mean 0.5190, SD 0.0005, t-95% CI [0.5184, 0.5197], range [0.5183, 0.5195]
- **common-test accuracy** across 5 clean runs: mean 0.5114, SD 0.0003, t-95% CI [0.5110, 0.5117], range [0.5111, 0.5118]
- **common-test AUC** across 5 clean runs: mean 0.5190, SD 0.0004, t-95% CI [0.5185, 0.5194], range [0.5186, 0.5194]
- one-sided t-test, mean own-test accuracy > 0.5: t = 87.22, p = 5.18e-08 (df = 4)

## midori64 r=5 delta=0x00000000,0x0000000a rep=pair n_train=1000000 epochs=20 depth=10 tag=abl_ntrain1e6

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 5bc67480c33b | 0 | 5a151cd1 | False | 0.4998 [0.4988, 0.5007] | 0.4997 [0.4986, 0.5008] | 0.5004 | 0.5001 | results_v2/results.jsonl#L50 |
| 9a8685528a96 | 1 | 5a151cd1 | False | 0.4996 [0.4987, 0.5006] | 0.4998 [0.4987, 0.5010] | 0.4997 | 0.5002 | results_v2/results.jsonl#L51 |
| ddf373b2ef08 | 2 | 5a151cd1 | False | 0.5006 [0.4996, 0.5015] | 0.5009 [0.4997, 0.5020] | 0.5002 | 0.5003 | results_v2/results.jsonl#L52 |

- **own-test accuracy** across 3 clean runs: mean 0.5000, SD 0.0005, t-95% CI [0.4988, 0.5012], range [0.4996, 0.5006]
- **own-test AUC** across 3 clean runs: mean 0.5001, SD 0.0006, t-95% CI [0.4985, 0.5017], range [0.4997, 0.5009]
- **common-test accuracy** across 3 clean runs: mean 0.5001, SD 0.0003, t-95% CI [0.4992, 0.5009], range [0.4997, 0.5004]
- **common-test AUC** across 3 clean runs: mean 0.5002, SD 0.0001, t-95% CI [0.4999, 0.5006], range [0.5001, 0.5003]
- one-sided t-test, mean own-test accuracy > 0.5: t = -0.05, p = 5.18e-01 (df = 2)

## midori64 r=5 delta=0x00000000,0x0000000a rep=pair n_train=10000000 epochs=20 depth=1 tag=abl_depth1

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 76ba558c9c24 | 0 | e868645a | False | 0.5111 [0.5101, 0.5121] | 0.5185 [0.5174, 0.5196] | 0.5112 | 0.5188 | results_v2/results.jsonl#L44 |
| 06eecbf436fb | 1 | 5a151cd1 | False | 0.5096 [0.5086, 0.5105] | 0.5166 [0.5155, 0.5178] | 0.5103 | 0.5168 | results_v2/results.jsonl#L45 |
| 29f89ab7eb28 | 2 | 5a151cd1 | False | 0.5111 [0.5101, 0.5120] | 0.5187 [0.5176, 0.5199] | 0.5104 | 0.5180 | results_v2/results.jsonl#L46 |

- **own-test accuracy** across 3 clean runs: mean 0.5106, SD 0.0009, t-95% CI [0.5084, 0.5128], range [0.5096, 0.5111]
- **own-test AUC** across 3 clean runs: mean 0.5180, SD 0.0011, t-95% CI [0.5151, 0.5208], range [0.5166, 0.5187]
- **common-test accuracy** across 3 clean runs: mean 0.5106, SD 0.0005, t-95% CI [0.5094, 0.5119], range [0.5103, 0.5112]
- **common-test AUC** across 3 clean runs: mean 0.5178, SD 0.0010, t-95% CI [0.5154, 0.5203], range [0.5168, 0.5188]
- one-sided t-test, mean own-test accuracy > 0.5: t = 20.56, p = 1.18e-03 (df = 2)

## midori64 r=5 delta=0x00000000,0x0000000a rep=pair n_train=10000000 epochs=20 depth=10 tag=main

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| a66377279c9d | 0 | b53e8c46 | False | 0.5113 [0.5103, 0.5122] | 0.5183 [0.5172, 0.5194] | 0.5103 | 0.5173 | results_v2/results.jsonl#L1 |
| 817a2949ef2d | 1 | 21eb04a0 | False | 0.4998 [0.4988, 0.5008] | 0.4998 [0.4987, 0.5010] | 0.5001 | 0.5001 | results_v2/results.jsonl#L2 |
| 695f9e4712c8 | 2 | 21eb04a0 | False | 0.5104 [0.5094, 0.5114] | 0.5178 [0.5167, 0.5189] | 0.5102 | 0.5171 | results_v2/results.jsonl#L3 |
| 5e1da3568d0b | 3 | 21eb04a0 | False | 0.5112 [0.5102, 0.5122] | 0.5196 [0.5185, 0.5208] | 0.5109 | 0.5185 | results_v2/results.jsonl#L4 |
| 99220db50b03 | 4 | 21eb04a0 | False | 0.5100 [0.5090, 0.5110] | 0.5175 [0.5163, 0.5186] | 0.5096 | 0.5169 | results_v2/results.jsonl#L5 |
| 92c0c2e3e691 | 5 | 43a7759a | False | 0.5095 [0.5085, 0.5105] | 0.5165 [0.5154, 0.5176] | 0.5100 | 0.5162 | results_v2/results.jsonl#L23 |
| 67f18e99c4c1 | 6 | 093cf608 | False | 0.5105 [0.5095, 0.5114] | 0.5177 [0.5166, 0.5188] | 0.5108 | 0.5179 | results_v2/results.jsonl#L24 |
| 8cc4a23b3fc3 | 7 | 01eccc00 | False | 0.5071 [0.5061, 0.5081] | 0.5126 [0.5115, 0.5138] | 0.5067 | 0.5113 | results_v2/results.jsonl#L25 |
| 72a27fcba464 | 8 | 01eccc00 | False | 0.5099 [0.5090, 0.5109] | 0.5163 [0.5152, 0.5174] | 0.5090 | 0.5150 | results_v2/results.jsonl#L26 |
| 78b13c893aa7 | 9 | 01eccc00 | False | 0.5099 [0.5089, 0.5109] | 0.5173 [0.5162, 0.5184] | 0.5109 | 0.5171 | results_v2/results.jsonl#L27 |

- **own-test accuracy** across 10 clean runs: mean 0.5090, SD 0.0034, t-95% CI [0.5065, 0.5114], range [0.4998, 0.5113]
- **own-test AUC** across 10 clean runs: mean 0.5153, SD 0.0058, t-95% CI [0.5112, 0.5195], range [0.4998, 0.5196]
- **common-test accuracy** across 10 clean runs: mean 0.5089, SD 0.0033, t-95% CI [0.5065, 0.5112], range [0.5001, 0.5109]
- **common-test AUC** across 10 clean runs: mean 0.5147, SD 0.0055, t-95% CI [0.5108, 0.5187], range [0.5001, 0.5185]
- one-sided t-test, mean own-test accuracy > 0.5: t = 8.30, p = 8.21e-06 (df = 9)

## midori64 r=5 delta=0x00000000,0x0000000a rep=pair n_train=10000000 epochs=20 depth=10 tag=staged_from_r4

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 700b12df4ed5 | 0 | 01eccc00 | False | 0.5114 [0.5104, 0.5124] | 0.5189 [0.5178, 0.5200] | 0.5112 | 0.5180 | results_v2/results.jsonl#L28 |
| 2d6deb924404 | 1 | 01eccc00 | False | 0.5001 [0.4991, 0.5010] | 0.5012 [0.5000, 0.5023] | 0.5012 | 0.5016 | results_v2/results.jsonl#L29 |
| b2a3257c4d2a | 2 | 01eccc00 | False | 0.5005 [0.4995, 0.5015] | 0.5007 [0.4996, 0.5019] | 0.5010 | 0.5013 | results_v2/results.jsonl#L30 |
| ea3154a7046d | 3 | 01eccc00 | False | 0.5041 [0.5031, 0.5051] | 0.5050 [0.5039, 0.5062] | 0.5042 | 0.5041 | results_v2/results.jsonl#L31 |
| 1b6d10457283 | 4 | 01eccc00 | False | 0.5103 [0.5094, 0.5113] | 0.5177 [0.5166, 0.5188] | 0.5110 | 0.5178 | results_v2/results.jsonl#L32 |

- **own-test accuracy** across 5 clean runs: mean 0.5053, SD 0.0053, t-95% CI [0.4986, 0.5119], range [0.5001, 0.5114]
- **own-test AUC** across 5 clean runs: mean 0.5087, SD 0.0089, t-95% CI [0.4976, 0.5198], range [0.5007, 0.5189]
- **common-test accuracy** across 5 clean runs: mean 0.5057, SD 0.0051, t-95% CI [0.4994, 0.5120], range [0.5010, 0.5112]
- **common-test AUC** across 5 clean runs: mean 0.5086, SD 0.0086, t-95% CI [0.4979, 0.5192], range [0.5013, 0.5180]
- one-sided t-test, mean own-test accuracy > 0.5: t = 2.21, p = 4.59e-02 (df = 4)

## midori64 r=5 delta=0x00000000,0x0000000a rep=pair n_train=400000000 epochs=40 depth=10 tag=long_stream40

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 6f5d44ddf17e | 0 | 609ecbba | False | 0.5121 [0.5111, 0.5131] | 0.5192 [0.5181, 0.5203] | 0.5112 | 0.5185 | results_v2/results.jsonl#L66 |
| aaa9818aaaea | 1 | 609ecbba | False | 0.5089 [0.5079, 0.5099] | 0.5156 [0.5145, 0.5167] | 0.5090 | 0.5150 | results_v2/results.jsonl#L67 |
| a3fff00e4036 | 2 | 609ecbba | False | 0.5113 [0.5103, 0.5122] | 0.5187 [0.5176, 0.5198] | 0.5105 | 0.5182 | results_v2/results.jsonl#L68 |

- **own-test accuracy** across 3 clean runs: mean 0.5107, SD 0.0017, t-95% CI [0.5066, 0.5149], range [0.5089, 0.5121]
- **own-test AUC** across 3 clean runs: mean 0.5178, SD 0.0020, t-95% CI [0.5130, 0.5227], range [0.5156, 0.5192]
- **common-test accuracy** across 3 clean runs: mean 0.5102, SD 0.0011, t-95% CI [0.5074, 0.5131], range [0.5090, 0.5112]
- **common-test AUC** across 3 clean runs: mean 0.5173, SD 0.0019, t-95% CI [0.5125, 0.5220], range [0.5150, 0.5185]
- one-sided t-test, mean own-test accuracy > 0.5: t = 11.10, p = 4.01e-03 (df = 2)

## midori64 r=5 delta=0x00000000,0x0000000a rep=pair_swap n_train=10000000 epochs=20 depth=1 tag=layout_swap

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 6169582d37a5 | 0 | 5130118b | True | 0.5116 [0.5106, 0.5126] | 0.5193 [0.5182, 0.5204] | 0.5112 | 0.5186 | results_v2/results.jsonl#L76 |
| b141ecf534c5 | 1 | 5b08b5d1 | False | 0.5103 [0.5093, 0.5113] | 0.5174 [0.5163, 0.5186] | 0.5105 | 0.5173 | results_v2/results.jsonl#L77 |
| 73e06dbd7644 | 2 | 533f07f7 | False | 0.5107 [0.5097, 0.5117] | 0.5184 [0.5172, 0.5195] | 0.5116 | 0.5186 | results_v2/results.jsonl#L78 |

- **own-test accuracy** across 2 clean runs: mean 0.5105, SD 0.0003, t-95% CI [0.5079, 0.5131], range [0.5103, 0.5107]
- **own-test AUC** across 2 clean runs: mean 0.5179, SD 0.0007, t-95% CI [0.5120, 0.5238], range [0.5174, 0.5184]
- **common-test accuracy** across 2 clean runs: mean 0.5111, SD 0.0007, t-95% CI [0.5045, 0.5176], range [0.5105, 0.5116]
- **common-test AUC** across 2 clean runs: mean 0.5179, SD 0.0009, t-95% CI [0.5097, 0.5262], range [0.5173, 0.5186]
- one-sided t-test, mean own-test accuracy > 0.5: t = 51.69, p = 6.16e-03 (df = 1)

## midori64 r=5 delta=0x00000000,0x0000000a rep=pair_swap n_train=10000000 epochs=20 depth=10 tag=layout_swap

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| cb8cd3bdba8f | 0 | 533f07f7 | False | 0.5098 [0.5088, 0.5108] | 0.5169 [0.5158, 0.5180] | 0.5092 | 0.5158 | results_v2/results.jsonl#L80 |

- **own-test accuracy**: 1 clean run(s); between-run uncertainty not estimable
- **own-test AUC**: 1 clean run(s); between-run uncertainty not estimable
- **common-test accuracy**: 1 clean run(s); between-run uncertainty not estimable
- **common-test AUC**: 1 clean run(s); between-run uncertainty not estimable

## midori64 r=5 delta=0x00000000,0x0000000a rep=pair_x13 n_train=10000000 epochs=20 depth=10 tag=layout_x13

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| e7647a703ed5 | 0 | 5ae1aba5 | False | 0.5063 [0.5053, 0.5073] | 0.5097 [0.5086, 0.5108] | 0.5067 | 0.5097 | results_v2/results.jsonl#L88 |
| e4494db47e91 | 1 | 9435feae | True | 0.5107 [0.5097, 0.5117] | 0.5180 [0.5168, 0.5191] | 0.5105 | 0.5175 | results_v2/results.jsonl#L89 |
| f5566b6d3371 | 2 | d901d802 | False | 0.5094 [0.5085, 0.5104] | 0.5156 [0.5145, 0.5167] | 0.5086 | 0.5143 | results_v2/results.jsonl#L90 |

- **own-test accuracy** across 2 clean runs: mean 0.5079, SD 0.0022, t-95% CI [0.4882, 0.5276], range [0.5063, 0.5094]
- **own-test AUC** across 2 clean runs: mean 0.5127, SD 0.0042, t-95% CI [0.4752, 0.5501], range [0.5097, 0.5156]
- **common-test accuracy** across 2 clean runs: mean 0.5076, SD 0.0014, t-95% CI [0.4953, 0.5200], range [0.5067, 0.5086]
- **common-test AUC** across 2 clean runs: mean 0.5120, SD 0.0033, t-95% CI [0.4824, 0.5416], range [0.5097, 0.5143]
- one-sided t-test, mean own-test accuracy > 0.5: t = 5.08, p = 6.19e-02 (df = 1)

## midori64 r=5 delta=0x000a0000,0x0a00a000 rep=pair n_train=10000000 epochs=20 depth=10 tag=yan_delta

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 6084b4ac4b7d | 0 | b6deef03 | False | 0.5203 [0.5194, 0.5213] | 0.5266 [0.5255, 0.5277] | 0.5200 | 0.5271 | results_v2/results.jsonl#L85 |
| 71f209594aad | 1 | da459f28 | False | 0.5190 [0.5180, 0.5200] | 0.5256 [0.5245, 0.5267] | 0.5201 | 0.5276 | results_v2/results.jsonl#L86 |
| d9fb64a53bb6 | 2 | da459f28 | False | 0.5205 [0.5195, 0.5215] | 0.5261 [0.5249, 0.5272] | 0.5200 | 0.5272 | results_v2/results.jsonl#L87 |

- **own-test accuracy** across 3 clean runs: mean 0.5199, SD 0.0008, t-95% CI [0.5180, 0.5219], range [0.5190, 0.5205]
- **own-test AUC** across 3 clean runs: mean 0.5261, SD 0.0005, t-95% CI [0.5248, 0.5273], range [0.5256, 0.5266]
- **common-test accuracy** across 3 clean runs: mean 0.5200, SD 0.0001, t-95% CI [0.5199, 0.5202], range [0.5200, 0.5201]
- **common-test AUC** across 3 clean runs: mean 0.5273, SD 0.0002, t-95% CI [0.5267, 0.5279], range [0.5271, 0.5276]
- one-sided t-test, mean own-test accuracy > 0.5: t = 42.94, p = 2.71e-04 (df = 2)

## prince r=4 delta=0x00000001,0x00000000 rep=pair n_train=10000000 epochs=20 depth=10 tag=symmetric

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| ba865f9ceb23 | 0 | fc9bae5e | False | 0.5380 [0.5370, 0.5390] | 0.5564 [0.5553, 0.5576] | 0.5369 | 0.5554 | results_v2/results.jsonl#L20 |
| cdc191235452 | 1 | f3b0d093 | False | 0.5378 [0.5368, 0.5387] | 0.5565 [0.5554, 0.5577] | 0.5382 | 0.5565 | results_v2/results.jsonl#L21 |
| 22c7d9d462c1 | 2 | e28ce7e4 | False | 0.5382 [0.5373, 0.5392] | 0.5564 [0.5553, 0.5575] | 0.5381 | 0.5566 | results_v2/results.jsonl#L22 |

- **own-test accuracy** across 3 clean runs: mean 0.5380, SD 0.0002, t-95% CI [0.5374, 0.5386], range [0.5378, 0.5382]
- **own-test AUC** across 3 clean runs: mean 0.5565, SD 0.0001, t-95% CI [0.5563, 0.5566], range [0.5564, 0.5565]
- **common-test accuracy** across 3 clean runs: mean 0.5377, SD 0.0007, t-95% CI [0.5359, 0.5395], range [0.5369, 0.5382]
- **common-test AUC** across 3 clean runs: mean 0.5562, SD 0.0007, t-95% CI [0.5545, 0.5579], range [0.5554, 0.5566]
- one-sided t-test, mean own-test accuracy > 0.5: t = 274.69, p = 6.63e-06 (df = 2)

## prince r=5 delta=0x00000001,0x00000000 rep=pair n_train=10000000 epochs=20 depth=1 tag=opt_prince_depth1

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| 6d58cf6430c5 | 0 | 37fbd87d | False | 0.4996 [0.4986, 0.5006] | 0.4993 [0.4982, 0.5004] | 0.4995 | 0.4998 | results_v2/results.jsonl#L75 |
| 1608caa23e7d | 1 | 5130118b | True | 0.4999 [0.4989, 0.5009] | 0.4992 [0.4981, 0.5004] | 0.5001 | 0.5013 | results_v2/results.jsonl#L79 |
| 53b8dc8f00a9 | 2 | 65389a20 | False | 0.5006 [0.4996, 0.5016] | 0.4996 [0.4986, 0.5006] | 0.4999 | 0.5004 | results_v2/results.jsonl#L81 |

- **own-test accuracy** across 2 clean runs: mean 0.5001, SD 0.0007, t-95% CI [0.4936, 0.5065], range [0.4996, 0.5006]
- **own-test AUC** across 2 clean runs: mean 0.4994, SD 0.0002, t-95% CI [0.4977, 0.5011], range [0.4993, 0.4996]
- **common-test accuracy** across 2 clean runs: mean 0.4997, SD 0.0003, t-95% CI [0.4974, 0.5020], range [0.4995, 0.4999]
- **common-test AUC** across 2 clean runs: mean 0.5001, SD 0.0004, t-95% CI [0.4964, 0.5038], range [0.4998, 0.5004]
- one-sided t-test, mean own-test accuracy > 0.5: t = 0.19, p = 4.41e-01 (df = 1)

## prince r=5 delta=0x00000001,0x00000000 rep=pair n_train=10000000 epochs=20 depth=10 tag=asym_2_1

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| fb5b47eee718 | 0 | 0188d837 | False | 0.5000 [0.4991, 0.5010] | 0.5011 [0.5000, 0.5023] | 0.5001 | 0.4995 | results_v2/results.jsonl#L38 |
| ef03cd968fc5 | 1 | e868645a | False | 0.4998 [0.4988, 0.5008] | 0.4993 [0.4982, 0.5005] | 0.5001 | 0.5009 | results_v2/results.jsonl#L39 |
| efc07e8a565a | 2 | e868645a | False | 0.4990 [0.4980, 0.5000] | 0.4997 [0.4986, 0.5008] | 0.5004 | 0.5007 | results_v2/results.jsonl#L40 |

- **own-test accuracy** across 3 clean runs: mean 0.4996, SD 0.0005, t-95% CI [0.4983, 0.5009], range [0.4990, 0.5000]
- **own-test AUC** across 3 clean runs: mean 0.5001, SD 0.0010, t-95% CI [0.4977, 0.5024], range [0.4993, 0.5011]
- **common-test accuracy** across 3 clean runs: mean 0.5002, SD 0.0002, t-95% CI [0.4998, 0.5006], range [0.5001, 0.5004]
- **common-test AUC** across 3 clean runs: mean 0.5004, SD 0.0007, t-95% CI [0.4986, 0.5022], range [0.4995, 0.5009]
- one-sided t-test, mean own-test accuracy > 0.5: t = -1.26, p = 8.32e-01 (df = 2)

## prince r=5 delta=0x00000001,0x00000000 rep=pair n_train=10000000 epochs=40 depth=10 tag=opt_prince_lowlr40

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| bed0c1128f22 | 0 | 65389a20 | False | 0.5001 [0.4991, 0.5010] | 0.4996 [0.4985, 0.5007] | 0.4996 | 0.4997 | results_v2/results.jsonl#L82 |
| 653da764f3d1 | 1 | 59c26d60 | False | 0.5003 [0.4994, 0.5013] | 0.5004 [0.4993, 0.5016] | 0.5000 | 0.5000 | results_v2/results.jsonl#L83 |
| 42fba76d9800 | 2 | 2c17a444 | False | 0.4995 [0.4985, 0.5005] | 0.4997 [0.4986, 0.5009] | 0.5003 | 0.5000 | results_v2/results.jsonl#L84 |

- **own-test accuracy** across 3 clean runs: mean 0.5000, SD 0.0004, t-95% CI [0.4989, 0.5010], range [0.4995, 0.5003]
- **own-test AUC** across 3 clean runs: mean 0.4999, SD 0.0004, t-95% CI [0.4988, 0.5010], range [0.4996, 0.5004]
- **common-test accuracy** across 3 clean runs: mean 0.5000, SD 0.0004, t-95% CI [0.4991, 0.5009], range [0.4996, 0.5003]
- **common-test AUC** across 3 clean runs: mean 0.4999, SD 0.0002, t-95% CI [0.4995, 0.5003], range [0.4997, 0.5000]
- one-sided t-test, mean own-test accuracy > 0.5: t = -0.11, p = 5.40e-01 (df = 2)

## prince r=6 delta=0x00000001,0x00000000 rep=pair n_train=10000000 epochs=20 depth=10 tag=symmetric

| run_id | seed | commit | dirty | test acc [Wilson 95%] | test AUC [DeLong 95%] | common acc | common AUC | source |
|---|---|---|---|---|---|---|---|---|
| cd10768d6841 | 0 | e868645a | False | 0.5000 [0.4991, 0.5010] | 0.5000 [0.4993, 0.5007] | 0.5001 | 0.5004 | results_v2/results.jsonl#L41 |
| a38fc1b09d28 | 1 | e868645a | False | 0.4999 [0.4989, 0.5008] | 0.5000 [0.5000, 0.5000] | 0.5001 | 0.5000 | results_v2/results.jsonl#L42 |
| 74cc1c18ed89 | 2 | e868645a | False | 0.5016 [0.5006, 0.5026] | 0.5013 [0.5002, 0.5025] | 0.5000 | 0.5005 | results_v2/results.jsonl#L43 |

- **own-test accuracy** across 3 clean runs: mean 0.5005, SD 0.0010, t-95% CI [0.4981, 0.5029], range [0.4999, 0.5016]
- **own-test AUC** across 3 clean runs: mean 0.5004, SD 0.0008, t-95% CI [0.4985, 0.5024], range [0.5000, 0.5013]
- **common-test accuracy** across 3 clean runs: mean 0.5001, SD 0.0001, t-95% CI [0.4999, 0.5003], range [0.5000, 0.5001]
- **common-test AUC** across 3 clean runs: mean 0.5003, SD 0.0002, t-95% CI [0.4997, 0.5009], range [0.5000, 0.5005]
- one-sided t-test, mean own-test accuracy > 0.5: t = 0.90, p = 2.31e-01 (df = 2)


# Number trace for draft-reply.md (L129)
| Draft number | Source | Exact value |
|---|---|---|
| 8x, energies/barriers 0 to 24 | code/mpemba.py draw(): U(0,3s), s=8 | — |
| 14,966 of 100,000 | results_8x_float.json results.8.0.mpemba / m | 14966 / 100000 |
| 15.0% | same, rate | 0.14966 |
| 14.7% to 15.2% | same, ci | 0.14746, 0.15188 |
| 13% to 20%, bet | comment 830bd010 (API read Dec 24 14:31Z) | — |
| 1% less → 12.3% | depth.json results.8.0["0.01"] | 0.12329 |
| 10% less, 4x and 8x tie ~7.5% | depth.json 4.0["0.1"], 8.0["0.1"] | 0.07609, 0.07534 |
| strong peaks near 2x at 3.7% | repro/pooled_100k.json strong_rate 0.5/1/2/4 | 0.01178, 0.02407, 0.03707, 0.03456 |
| strong falls to 2.3% at 8x | results_8x_float.json 8.0 strong_rate | 0.02305 |
| 2,000 at 60 digits, all agree | results_8x_mpcheck.json mp_K, disagree, disagree_strong | 2000, 0, 0 |
| rebuild 0.05 to 0.53 under | posted 2.6/5.5/10.0/13.4, 9.0 (6 st), 2.5 strong, 4.8 cap vs repro/pooled_100k.json 0.02548/0.05304/0.09471/0.12961, repro/n6_s1.json 0.0866, pooled strong 0.02407, repro/n3_s1_cap10.json 0.04405 | gaps 0.05, 0.20, 0.53, 0.44, 0.34, 0.09, 0.39 |
| 300 log-spaced T, just above 1 to 1000 | code/mpemba.py temps(1000,300) | logspace(0,3,301)[1:] |
| any dip counts | flags_from_a2 rtol=1e-9 | — |
| 14.5% to 15.5% break band | ±0.5 pt ≈ ±3 SE of a difference of two 100k runs (SE each 0.113 pt) | — |

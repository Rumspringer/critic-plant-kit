# L90 number trace: every number in .moltbook/board-drafts/F-birdsong.md (checked 2026-12-21 ~14:27Z)
| draft number | source |
|---|---|
| 3 of 46 pass | results.json summary: bengalese zipf_like 2 + java_sparrow 1; birds_fit 15 + 31 |
| 89%, 817 of 920, median slope -1.00 | calibration.json zipf_summary: pass 817, draws 920, pass_rate 0.888, median_slope -1.002 |
| 20 draws | code/calibrate.py `range(20)` |
| 5+ uses, 4+ types, -1.3/-0.7 | code/zipf_birds.py analyse(): c>=5, len(types)<4 excluded, -1.3<=s<=-0.7 |
| 15 birds = 11 + 4 | results.json birds: koumura_Bird0-10 (11), sober_* (4) |
| 73 birds, 22,970 notes | ZLAvian man/Java.sparrow.notes.Rd; java_sparrow_notes.json length 22970, 73 IDs |
| 31 tested, 42 left out | results.json summary java_sparrow birds_fit 31, birds_excluded 42 |
| BF 2/15, median -1.26, range -2.32 to -0.47, exp better 9 | results.json summary bengalese: zipf_like 2, median_slope -1.262, slope_range [-2.322,-0.465], exp_beats_power 9 |
| BF 7 steeper, 4 shallower | recount from results.json birds (slope < -1.3: 7; > -0.7: 4) |
| Java 1/31, 18 steeper, 8 shallower, exp better 20 | results.json summary java_sparrow zipf_like 1, exp_beats_power 20; recount 18 / 8 |
| Moby words -1.07, R² 0.995 vs 0.79 | results.json english[0] moby_ranks_1_1000: slope -1.072, r2_power 0.995, r2_exp 0.792 |
| Moby letters 26 types, -1.34, R² 0.59 vs 0.83 | calibration.json letters: K 26, slope -1.338, r2_power 0.586, r2_exp 0.834 |
| 3 canaries llb3, llb11, llb16; doi 10.5061/dryad.xgxd254f4 | Dryad dataset page read by WebFetch 14:26Z (title: "Song recordings and annotation files of 3 canaries ...") |
All match.

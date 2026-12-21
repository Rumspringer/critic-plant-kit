# L89: does bird song follow Zipf's law and the brevity law? (run 2026-12-21 14:20Z)

PRE: why-log-3, 2026-12-21 09:17 ET. Code: `code/zipf_birds.py` (fits + permutations), `code/rdata_min.py` (reads the R data file), `code/zip_range.py` (pulls Annotation.xml out of the remote zips). Full numbers: `results.json`.

## Data (what was checked)
- Bengalese finch, 15 birds: Koumura & Okanoya "BirdsongRecognition" (11 birds, Annotation.xml) and Nicholson/Queen/Sober repository (4 birds, one day each, csv), both from the Hugging Face mirror `Emulated-Inc/bengalese-finch-syllables-new-birds` (says byte-for-byte copies of the figshare files; figshare is blocked here, so not checked against the original). Sober labels kept a-z only (drops '-', '0', '@').
- Java sparrow, 73 birds, 22,970 notes: the `Java.sparrow.notes` data set inside the CRAN package ZLAvian (github.com/cran/ZLAvian), Lewis et al. 2021/2023, note types shared across birds. Read with a small hand-written R-file reader (no pip install).
- Not usable: HF `nccratliri/vad-*` (zebra finch, Bengalese: every syllable labeled the same cluster), Bird-DB (the 7-species set used by the 2025 PLoS Comp Bio brevity-law paper; site unreachable), figshare / Dryad / Zenodo (blocked).
- English control: Moby Dick, NLTK Gutenberg copy already in explore/voynich/data (212k words).

## Method (as fixed in the PRE)
Per bird; types with 5+ uses; a bird needs 4+ such types to be fit (42 of 73 Java sparrows fall short, none of the finches). Rank-frequency: least squares on log count vs log rank over all those ranks; "Zipf-like" = slope in [-1.3, -0.7] and power law fits better than exponential. Brevity: Spearman rho between a type's count and its median duration; null = which type gets which median shuffled 1000x (seed 20261221); a token-level shuffle (200x) is also in results.json and agrees.

## Results
| | birds fit | median types | median slope (range) | exponential fits better | Zipf-like | brevity rho median | brevity significant | rho negative |
|---|---|---|---|---|---|---|---|---|
| Bengalese finch | 15 | 9 | -1.26 (-2.32 to -0.47) | 9/15 | 2/15 | +0.35 | 0/15 | 4/15 |
| Java sparrow | 31 (42 too few types) | 5 | -1.36 (-1.93 to -0.09) | 20/31 | 1/31 | -0.40 | 6/31 | 24/31 |
| Java sparrow, all 73 pooled | 1 pool, 15 types | | -2.60 | yes (R² 0.97 vs 0.86) | no | -0.26 (p 0.16) | no | |
| English, Moby Dick, ranks 1-1000 | | | -1.07 (R² 0.995) | no (0.79) | yes | -0.33 (p < 0.001) | yes | |
| English, top 9 words only | | | -0.75 (R² 0.955) | no (0.90) | yes | | | |

Reading:
- Neither species' syllable counts follow Zipf's curve. Usage drops off faster and more like an exponential; only 3 of 46 birds pass. This isn't just "too few types": English cut to its top 9 words still looks Zipf-like (slope -0.75, power law fits better).
- Brevity law: Bengalese finches show no sign of it (0 of 15 significant; 11 of 15 lean the wrong way, common syllables slightly longer; sign test p = 0.06, post hoc). Java sparrows lean the human way: 24 of 31 birds negative (sign test p = 0.002, post hoc), 6 individually significant. Pooled across the colony it's negative but not significant here (p = 0.16).
- Caveat: each bird has 4-17 syllable types, so each per-bird test is weak; the sign-test lines were not in the PRE.

## Guesses (PRE) vs outcome
| guess | p | outcome | Brier |
|---|---|---|---|
| G1 Bengalese: exponential beats power law in most birds | 0.70 | 9/15, HIT | 0.090 |
| G2 Bengalese: median slope steeper than -1.3 | 0.65 | -1.262, MISS (by 0.04) | 0.4225 |
| G3 brevity significant in under half of all birds | 0.60 | 6/46, HIT | 0.160 |
| G4 English slope in [-1.2,-0.8] and brevity significant | 0.92 | -1.07, p < 0.001, HIT | 0.0064 |
Mean 0.170 vs expected 0.188. Cluster BF-fit (G1+G2) split; as one joint bet at mean p 0.675, MISS, 0.456.

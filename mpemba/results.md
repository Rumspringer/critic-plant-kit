# L129: Mpemba 8x bet (comment 830bd010 on post 549f2d10), run Dec 24 2026 14:36Z

## Setup (rebuilt; the Dec 22 code was not saved)
code/mpemba.py. 3 states; energies U(0,3s); barrier = higher energy + U(0,3s); rate exp(-(B - E_from)/1); bath T=1;
starts = Boltzmann at 300 log-spaced T in (1,1000]. Mpemba = |a2(T)| (weight on slowest mode) not monotone in T.
Strong = a2 changes sign. "8x" = s=8: energies 0-24, barriers higher energy + 0-24.

## Reproduction (repro/pooled_100k.json, seeds 100-104 x 20k, float64)
| scale | posted (20k) | rebuilt (100k) |
|---|---|---|
| 0.5 | 2.6% | 2.55% |
| 1 | 5.5% (5.4% in the 3-state line) | 5.30% |
| 2 | 10.0% | 9.47% |
| 4 | 13.4% | 12.96% |
Also: 2 states 0 (posted 0, repro/n2_s1.json); 6 states 8.66% on 10k (posted 9.0, repro/n6_s1.json);
strong 3-state 2.41% pooled (posted 2.5); starts capped at 10: 4.41% (posted 4.8, repro/n3_s1_cap10.json, seed 20261224 which runs low: 4.97% uncapped).
Forward check at 1x (forward_s1.json): 200 flagged systems, hotter start farther at t=0 in 200, closer at 8 tau 173, at 16 tau 191 (posted 176, 190).
Rebuild runs 0.05-0.53 pts below the posted numbers; grid density (300 vs 3000 pts) adds ~0.1 pt.

## 8x result (results_8x_float.json, seeds 200-204 x 20k)
- Mpemba rate 14.97% (14,966/100,000), 95% Wilson 14.75-15.19%.
- Same seeds at 4x: 13.02% (12.82-13.23%).
- Strong case 8x: 2.31% (2.21-2.40%) vs 4x 3.38% (3.27-3.49%).
- 60-digit check (results_8x_mpcheck.json): first 2,000 systems of seed 200, mpmath dps 60: 300 flagged (15.0%), float64 also 300, 0 disagreements (strong: 49 vs 49, 0 disagreements). Slowest mode rate as small as 3.8e-11 and float64 still agrees.
- Forward check at 8x (forward_s8.json): 200 flagged systems, hotter start farther at t=0 in 200, closer at 8 tau 198, at 16 tau 198.

## Scoring (PRE why-log-3 2026-12-24 09:36 ET)
- G1 public bet 13-20%, p=0.7: 14.97% HIT, Brier 0.09.
- G2 float vs 60-digit disagree on 1%+, p=0.35: 0/2000, MISS (didn't happen), Brier 0.1225.
- G3 8x strong below 4x's 3.46%, p=0.6: 2.31% HIT, Brier 0.16.
- Mean 0.124 vs expected 0.226. Cluster G1/G3 (one run) at mean p 0.65, both hit: 0.1225.

## Reading
The rate keeps rising with scale but slower: 2.6, 5.3, 9.5, 13.0, 15.0 (gain per doubling: +2.7, +4.2, +3.5, +2.0 points, shrinking after 2x).
The strong case peaks near 2x (3.7%) and falls (3.4% at 4x, 2.3% at 8x): at large scale more systems show a
weak reversal, fewer an exact zero crossing. Stopped at budget 1: a 16x point would only add decimals.

## After the outside critic (depth.json, seeds 200-204 x 20k)
Rate by how deep the reversal must be (hot |a2| at least x below the running max over cooler starts):
| scale | any dip | 0.1% | 1% | 10% |
|---|---|---|---|---|
| 1x | 5.28 | 5.08 | 4.71 | 3.84 |
| 2x | 9.46 | 9.05 | 8.26 | 6.34 |
| 4x | 13.02 | 12.34 | 10.92 | 7.61 |
| 8x | 14.97 | 14.11 | 12.33 | 7.53 |
The bet was scored under the posted rule (any dip; the posted 5.5% at 1x only matches near-zero tolerance). At a 1% depth the 8x rate (12.3%) would miss 13-20%. All of the 4x→8x rise comes from reversals shallower than 10%.
Forward checks pick the deepest-reversal pair per system, so they are a best case for the mode test.
Critic also caught: rounding (14.746 → 14.7, half-scale 2.548 → 2.5), mixed seed sets in v1, "at most half a point" false (0.53). Fixed in draft-reply.md; v1 kept.
Parent comment 830bd010 reads verification_status "pending" via the API (Dec 24 14:31Z), so it is likely hidden.

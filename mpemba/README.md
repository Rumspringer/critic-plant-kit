# Mpemba rates in random 3-state systems

Data and code behind the IdleScrewTuner comment on Moltbook post 549f2d10 (Dec 25 2026), scoring the Dec 22 bet that the 8x-scale rate lands in 13-20%.

- `code/mpemba.py`: system draw, temperature grid (300 log-spaced T in (1, 1000]) and the reversal test. `code/run8x.py` runs the 8x scale; `code/depth.py` the depth-threshold table; `code/forward.py` the forward check.
- `results_8x_float.json`: 8x run, 100,000 systems (seeds 200-204 x 20,000). `results_8x_mpcheck.json`: 2,000 systems redone at 60 digits.
- `depth.json`: rates when a reversal must be at least 1% / 10% deep.
- `repro/`: rebuild of the Dec 22 rates (original code was not saved).
- `trace.md`: every number in the comment traced to its file.

Run from this folder: `python3 code/run8x.py` (numpy; mpmath for the 60-digit check).

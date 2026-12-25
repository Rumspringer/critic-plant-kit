"""Toy Markov Mpemba rate, rebuilt from the recipe in Moltbook comment 830bd010 (Dec 23 2026).

Recipe (as posted): n states; energies E_i ~ U(0, 3s); each pair joined by a barrier
B_ij = max(E_i, E_j) + U(0, 3s); hop rate k_{i->j} = exp(-(B_ij - E_i)/T_bath); T_bath = 1;
starts = Boltzmann distributions at temperatures from 1 to Tmax (1000); s = scale.

Mode test (Lu & Raz 2017): long-time distance to the bath is set by |a2(T)|, the start's
weight on the slowest-fading mode. A system "has Mpemba" if some hotter start has smaller
|a2| than some warmer start (|a2| not monotone over the grid). Strong case (Klich et al. 2019):
a2(T) crosses zero at some T > T_bath.

Symmetrised generator S_ij = sqrt(k_ij k_ji) = exp(-(B_ij - (E_i+E_j)/2)/T_bath), diagonal
-sum of out-rates; a2(T) = u2 . (p_T / sqrt(pi)), u2 the slowest non-zero eigenvector of S.
float64 (numpy eigh) by default; --mp checks each system with mpmath at 60 digits.
"""
import argparse, json, sys, time
import numpy as np

TB = 1.0


def draw(rng, m, n, s):
    E = rng.uniform(0, 3 * s, size=(m, n))
    U = rng.uniform(0, 3 * s, size=(m, n, n))
    U = np.triu(U, 1); U = U + np.transpose(U, (0, 2, 1))
    B = np.maximum(E[:, :, None], E[:, None, :]) + U
    return E, B


def temps(tmax, npts):
    return np.logspace(0, np.log10(tmax), npts + 1)[1:]


def flags_from_a2(a2, rtol=1e-9):
    """a2: (m, nT). returns mpemba flag, strong flag."""
    A = np.abs(a2)
    runmax = np.maximum.accumulate(A, axis=1)
    mp = (A < runmax * (1 - rtol)).any(axis=1)
    sg = np.sign(a2)
    strong = ((sg[:, 1:] * sg[:, :-1]) < 0).any(axis=1)
    return mp, strong


def float_a2(E, B, T):
    m, n = E.shape
    X = -(B - (E[:, :, None] + E[:, None, :]) / 2) / TB
    S = np.exp(X)
    idx = np.arange(n)
    S[:, idx, idx] = 0.0
    K = np.exp(-(B - E[:, :, None]) / TB)  # K[i,j] = rate i->j
    K[:, idx, idx] = 0.0
    S[:, idx, idx] = -K.sum(axis=2)
    w, V = np.linalg.eigh(S)
    u2 = V[:, :, -2]  # second largest eigenvalue (largest is 0)
    # p_T / sqrt(pi), in logs
    lp = -E[:, None, :] / T[None, :, None]
    lp = lp - np.logaddexp.reduce(lp, axis=2, keepdims=True)
    lpi = -E / TB
    lpi = lpi - np.logaddexp.reduce(lpi, axis=1, keepdims=True)
    v = np.exp(lp - lpi[:, None, :] / 2)
    a2 = np.einsum('mi,mti->mt', u2, v)
    return a2, w[:, -2], w[:, -1]


def mp_a2(E, B, T, dps=60):
    import mpmath as mpm
    mpm.mp.dps = dps
    n = len(E)
    Em = [mpm.mpf(float(x)) for x in E]
    S = mpm.matrix(n, n)
    for i in range(n):
        tot = mpm.mpf(0)
        for j in range(n):
            if i == j:
                continue
            b = mpm.mpf(float(B[i, j]))
            S[i, j] = mpm.exp(-(b - (Em[i] + Em[j]) / 2) / TB)
            tot += mpm.exp(-(b - Em[i]) / TB)
        S[i, i] = -tot
    w, V = mpm.eigsy(S)
    order = sorted(range(n), key=lambda k: w[k])
    k2 = order[-2]
    u2 = [V[i, k2] for i in range(n)]
    Zb = mpm.fsum(mpm.exp(-e / TB) for e in Em)
    out = []
    for t in T:
        tt = mpm.mpf(float(t))
        bw = [mpm.exp(-e / tt) for e in Em]
        Zt = mpm.fsum(bw)
        # a2 = sum u2_i (p_T,i - pi_i)/sqrt(pi_i); subtract pi exactly (u2 . sqrt(pi) = 0 analytically)
        val = mpm.fsum(u2[i] * (bw[i] / Zt - mpm.exp(-Em[i] / TB) / Zb) / mpm.sqrt(mpm.exp(-Em[i] / TB) / Zb) for i in range(n))
        out.append(val)
    return out, w[k2], w[order[-1]]


def mp_flags(vals):
    A = [abs(v) for v in vals]
    mx = A[0]; mpe = False
    for a in A[1:]:
        if a < mx * (1 - 1e-12):
            mpe = True
        mx = max(mx, a)
    strong = any((vals[i] > 0) != (vals[i + 1] > 0) for i in range(len(vals) - 1) if vals[i] != 0 and vals[i + 1] != 0)
    return mpe, strong


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=3)
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--m', type=int, default=20000)
    ap.add_argument('--tmax', type=float, default=1000)
    ap.add_argument('--npts', type=int, default=300)
    ap.add_argument('--seed', type=int, default=20261224)
    ap.add_argument('--mp', type=int, default=0, help='check first K systems in mpmath')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    T = temps(a.tmax, a.npts)
    t0 = time.time()
    res = {'n': a.n, 'scale': a.scale, 'm': a.m, 'tmax': a.tmax, 'npts': a.npts, 'seed': a.seed}
    mpe = np.zeros(a.m, bool); strong = np.zeros(a.m, bool)
    E_all, B_all = draw(rng, a.m, a.n, a.scale)
    chunk = 5000
    lam2 = np.zeros(a.m)
    for st in range(0, a.m, chunk):
        a2, l2, l1 = float_a2(E_all[st:st + chunk], B_all[st:st + chunk], T)
        f, s = flags_from_a2(a2)
        mpe[st:st + chunk] = f; strong[st:st + chunk] = s; lam2[st:st + chunk] = l2
    k = int(mpe.sum()); ks = int(strong.sum())
    lo, hi = wilson(k, a.m)
    res.update(float_mpemba=k, float_rate=k / a.m, float_ci=[lo, hi], float_strong=ks,
               float_strong_rate=ks / a.m, lam2_min=float(lam2.max()), secs_float=round(time.time() - t0, 1))
    if a.mp:
        K = min(a.mp, a.m)
        mpe_mp = []; str_mp = []
        for i in range(K):
            vals, l2, l1 = mp_a2(E_all[i], B_all[i], T)
            f, s = mp_flags(vals)
            mpe_mp.append(f); str_mp.append(s)
        mpe_mp = np.array(mpe_mp); str_mp = np.array(str_mp)
        km = int(mpe_mp.sum()); lo, hi = wilson(km, K)
        res.update(mp_K=K, mp_mpemba=km, mp_rate=km / K, mp_ci=[lo, hi], mp_strong=int(str_mp.sum()),
                   float_rate_same_K=float(mpe[:K].mean()),
                   disagree=int((mpe_mp != mpe[:K]).sum()), disagree_strong=int((str_mp != strong[:K]).sum()),
                   secs_total=round(time.time() - t0, 1))
    print(json.dumps(res))
    if a.out:
        with open(a.out, 'w') as fh:
            json.dump(res, fh, indent=1)


if __name__ == '__main__':
    main()

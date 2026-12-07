"""Top-K recommendation game on Synthetic Dataset-1 (arXiv 2302.01971v2): welfare, creator utility,
brute-force optimum and the minimum-welfare coarse correlated equilibrium by linear program.

Relevance is binary (action j scores 1 on user cluster j, 0 elsewhere), so a cluster's outcome depends
only on r relevant and q irrelevant creators shown. A noise model supplies pi(r, q), the welfare of one
user, and share(r, q, relevant), the choice probability of one shown creator.
"""
import itertools
import math

import numpy as np
from scipy.optimize import linprog
from scipy.stats import norm

EULER_GAMMA = 0.5772156649015329


class Gumbel:
    """Lemma 1 closed forms: pi = beta log(r e^(1/beta) + q), softmax shares."""

    def __init__(self, beta):
        self.beta = beta
        self.e = math.exp(1.0 / beta)

    def pi(self, r, q):
        return self.beta * math.log(r * self.e + q) if r + q > 0 else 0.0

    def share(self, r, q, relevant):
        return (self.e if relevant else 1.0) / (r * self.e + q)


class Gaussian:
    """Probit choice with noise sd matched to Gumbel(scale beta): sd = beta pi / sqrt(6).

    pi is E[max over shown of sigma + noise] minus the mean of one noise draw, the same offset that
    separates Lemma 1's pi from the Gumbel expected maximum (beta times Euler's gamma); for Gaussian noise
    that mean is 0.
    """

    def __init__(self, beta, grid=40001):
        self.beta = beta
        self.sd = beta * math.pi / math.sqrt(6.0)
        self.z = np.linspace(-12.0, 12.0, grid)
        self.dz = self.z[1] - self.z[0]
        self.phi = norm.pdf(self.z)
        self._cache = {}

    def _compute(self, r, q):
        z, phi, dz, gap = self.z, self.phi, self.dz, 1.0 / self.sd
        rel = irr = 0.0
        if r > 0:
            rel = float(np.sum(phi * norm.cdf(z) ** (r - 1) * norm.cdf(z + gap) ** q) * dz)
        if q > 0:
            irr = float(np.sum(phi * norm.cdf(z) ** (q - 1) * norm.cdf(z - gap) ** r) * dz)
        # E[max] = sum over options of E[value; that option is the max]
        mean = 0.0
        if r > 0:
            mean += r * float(np.sum((1.0 + self.sd * z) * phi * norm.cdf(z) ** (r - 1) * norm.cdf(z + gap) ** q) * dz)
        if q > 0:
            mean += q * float(np.sum((self.sd * z) * phi * norm.cdf(z) ** (q - 1) * norm.cdf(z - gap) ** r) * dz)
        return mean, rel, irr

    def _get(self, r, q):
        if (r, q) not in self._cache:
            self._cache[(r, q)] = self._compute(r, q)
        return self._cache[(r, q)]

    def pi(self, r, q):
        return self._get(r, q)[0] if r + q > 0 else 0.0

    def share(self, r, q, relevant):
        return self._get(r, q)[1 if relevant else 2]


def bound(beta, K):
    """Theorem 1: PoA < 1 + 1/c(beta, K)."""
    b = math.exp(1.0 / beta) - 1.0
    c = (b + 1.0) * math.log(b + K) / ((b + K) * (math.log(b + K) - math.log(K)))
    return 1.0 + 1.0 / c


def cluster_sizes(n, m, seed):
    """|X_1| = m/2; the other n-1 sizes are a uniform random composition of m/2 into positive parts."""
    rng = np.random.default_rng(seed)
    half = m // 2
    if n == 2:
        return np.array([m - half, half], dtype=float)
    cuts = np.sort(rng.choice(np.arange(1, half), size=n - 2, replace=False))
    rest = np.diff(np.concatenate([[0], cuts, [half]]))
    return np.concatenate([[m - half], rest]).astype(float)


def profile_table(sizes, K, model):
    """Welfare W[s] and expected creator utility U[s, i] for every pure profile s (n creators, n actions)."""
    n = len(sizes)
    profiles = list(itertools.product(range(n), repeat=n))
    W = np.zeros(len(profiles))
    U = np.zeros((len(profiles), n))
    for idx, s in enumerate(profiles):
        counts = np.bincount(s, minlength=n)
        for j in range(n):
            c = int(counts[j])
            r = min(c, K)
            q = K - r
            pi = model.pi(r, q)
            W[idx] += sizes[j] * pi
            for i in range(n):
                if s[i] == j:
                    shown = 1.0 if c <= K else K / c
                    U[idx, i] += sizes[j] * pi * shown * model.share(r, q, True)
                elif q > 0:
                    shown = q / (n - c)
                    U[idx, i] += sizes[j] * pi * shown * model.share(r, q, False)
    return np.array(profiles), W, U


def poa(sizes, K, model):
    """Max welfare over pure profiles divided by the minimum expected welfare over CCE."""
    n = len(sizes)
    profiles, W, U = profile_table(sizes, K, model)
    powers = n ** np.arange(n - 1, -1, -1)
    rows = []
    for i in range(n):
        for a in range(n):
            dev = profiles.copy()
            dev[:, i] = a
            dev_idx = dev @ powers
            rows.append(U[dev_idx, i] - U[:, i])
    res = linprog(W, A_ub=np.array(rows), b_ub=np.zeros(len(rows)), A_eq=np.ones((1, len(W))), b_eq=[1.0],
                  bounds=(0, None), method="highs")
    if res.status != 0:
        raise RuntimeError(f"CCE LP failed: {res.message}")
    return float(W.max() / res.fun), float(W.max()), float(res.fun)

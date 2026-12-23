"""Teoremlerin ve kodun sayisal dogrulamasi.  Calistirma:  python -m pytest -q"""
from math import comb

import numpy as np
import pytest
from scipy.stats import kstest

from blotto import samplers as SM
from blotto.discrete import Game, compositions, solve_lp, regret_matching_plus
from blotto.exact_k3 import marginal_cdf, exploitability_k3, payoff_maj

RNG = np.random.default_rng(7)


# ------------------------------------------------------------- kesikli cozucu
@pytest.mark.parametrize("K,S", [(2, 5), (3, 7), (4, 6), (5, 4)])
def test_compositions(K, S):
    c = compositions(S, K)
    assert len(c) == comb(S + K - 1, K - 1)
    assert (c.sum(1) == S).all() and (c >= 0).all()
    assert len(np.unique(c, axis=0)) == len(c)


def _full_matrix(g, rule):
    A = g.comps[:, None, :].astype(int)
    B = g.comps[None, :, :].astype(int)
    d = np.sign(A - B).sum(2)
    return np.sign(d) if rule == "maj" else d / g.K


@pytest.mark.parametrize("K,S", [(3, 8), (4, 6), (5, 5)])
@pytest.mark.parametrize("rule", ["maj", "add"])
def test_reduction_is_exact(K, S, rule):
    """Lemma 3-4: indirgenmis M ters-simetrik ve yorunge-somurulebilirligi = tam oyun somurulebilirligi."""
    g = Game(K, S)
    M = g.M[rule]
    assert np.abs(M + M.T).max() < 1e-12
    U = _full_matrix(g, rule)
    for _ in range(5):
        p = RNG.dirichlet(np.ones(g.n_orb) * 0.3)
        full = g.full_strategy(p)
        assert abs(full.sum() - 1) < 1e-12
        assert abs((U @ full).max() - g.exploitability(p, rule)) < 1e-12
    p, t = solve_lp(M)
    full = g.full_strategy(p)
    assert abs(t) < 1e-9
    assert (U @ full).max() < 1e-9          # tam oyunda hicbir saf sapma kazandirmiyor
    assert abs(full @ U @ full) < 1e-12      # oyun degeri 0


def test_regret_matching_converges():
    g = Game(3, 10)
    q, h = regret_matching_plus(g.M["maj"], 5000, record_every=500)
    assert h[-1][1] < 5e-3 and h[-1][1] < h[0][1]


# ------------------------------------------------------------- surekli K=3
def test_k3_never_sweep_and_rules_proportional():
    """Lemma 1: K=3, esit butce -> skor her zaman 2-1/1-2; u_maj = 3 * u_add."""
    X = SM.simplex(RNG, 200_000)
    Y = SM.simplex(RNG, 200_000)
    d = np.sign(Y - X).sum(1)
    assert set(np.unique(d)) <= {-1, 1}


def test_gross_exact_uniform_marginals():
    X = SM.gross_exact_k3(RNG, 300_000)
    assert np.allclose(X.sum(1), 1) and X.min() >= -1e-12 and X.max() <= 2 / 3 + 1e-12
    for i in range(3):
        assert kstest(X[:, i], "uniform", args=(0, 2 / 3)).pvalue > 1e-3


@pytest.mark.parametrize("K", [2, 3, 4, 5, 6, 7, 8])
def test_uniform_marginal_general(K):
    X = SM.uniform_marginal_general(RNG, 200_000, K)
    assert np.allclose(X.sum(1), 1) and X.min() >= -1e-12
    for i in range(K):
        assert kstest(X[:, i], "uniform", args=(0, 2 / K)).pvalue > 1e-3


def test_heuristic_weight_is_valid_probability():
    n = 1500
    i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
    m = i + j <= n
    x = np.stack([i[m], j[m], n - i[m] - j[m]], 1) / n
    x = x[(x <= 2 / 3).all(1)]
    assert SM.heuristic_weight(x).max() <= 1.0


@pytest.mark.parametrize("name", list(SM.LEGACY_K3))
def test_marginal_cdf_matches_sampler(name):
    X = SM.LEGACY_K3[name](RNG, 300_000)[:, 0]
    F = marginal_cdf(name)
    D = kstest(X, lambda t: F(t)).statistic
    assert D < 0.006, D


def test_exact_exploitability_values():
    v, _ = exploitability_k3(marginal_cdf("gross_exact_k3"))
    assert abs(v) < 1e-9
    v, _ = exploitability_k3(marginal_cdf("hexagon_rejection"))
    assert abs(v - 1 / 6) < 1e-6


def test_marginal_formula_vs_direct_simulation():
    """Teorem 1 formulu dogrudan simulasyonla tutarli mi (K=3, y=(.5,.5,0) ve rastgele y)."""
    for name in SM.LEGACY_K3:
        X = SM.LEGACY_K3[name](RNG, 400_000)
        F = marginal_cdf(name)
        for y in (np.array([0.5, 0.5, 0.0]), np.array([0.45, 0.35, 0.2])):
            u = np.sign(np.sign(y - X).sum(1))
            se = u.std() / np.sqrt(len(u))
            assert abs(u.mean() - payoff_maj(F, y)[0]) < 4.5 * se + 1e-4


def test_k4_antipodal_pairs_majority_equilibrium():
    """Teorem 4: K=4'te bagimsiz antipodal ciftler cogunluk kuralinda kesin Nash dengesidir;
    y_i <= 1/2 ise E[u_maj(y, X)] = 0, y_1 > 1/2 ise E[u_maj(y, X)] < 0."""
    X = SM.uniform_marginal_general(RNG, 500_000, 4)
    for y in (np.array([1 / 3, 1 / 3, 1 / 3, 0.0]), np.array([0.48, 0.48, 0.04, 0.0])):
        u = np.sign(np.sign(y - X).sum(1))
        assert abs(u.mean()) < 4.5 * u.std() / np.sqrt(len(u))
    y_over = np.array([0.7, 0.15, 0.15, 0.0])  # p1 < 2*delta => kesin negatif getiri
    u_over = np.sign(np.sign(y_over - X).sum(1))
    assert u_over.mean() < -0.1


def test_k5_additive_and_majority_equilibria_disjoint():
    """K=5, S=15 kesikli oyunda toplam oyununun hicbir dengesi cogunluk oyununun dengesi degildir."""
    g = Game(5, 15)
    _, min_maj_expl = solve_lp(g.M["maj"], extra_ub=g.M["add"])
    assert min_maj_expl > 1e-3


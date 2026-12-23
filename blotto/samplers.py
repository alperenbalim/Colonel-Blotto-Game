"""Surekli Blotto stratejileri (butce = 1, K cephe). Hepsi vektorize: (n, K) dizi dondurur.

Eski projedeki uc sampler (hexagon_rejection, copula_conditional, gross_heuristic) birebir
korunmustur ki ne kadar somurulebilir olduklari olculebilsin. Yeni ikisi
(gross_exact_k3, uniform_marginal_general) kanitli olarak her cephede U[0, 2/K] marjinali verir;
kanitlar docs/PROOFS.md icindedir.
"""
import numpy as np

MX3 = 2.0 / 3.0


def simplex(rng, n, K=3):
    """Simpleks uzerinde duzgun (Dirichlet(1,...,1))."""
    e = rng.exponential(size=(n, K))
    return e / e.sum(1, keepdims=True)


def hexagon_rejection(rng, n):
    """ESKI: altigen {x_i <= 2/3} uzerinde 2B-duzgun (blotto_hexagon.py)."""
    out, got = [], 0
    while got < n:
        x = simplex(rng, min(2 * n + 16, 2_000_000))
        x = x[(x <= MX3).all(1)]
        out.append(x)
        got += len(x)
    return np.vstack(out)[:n]


def _shuffle_rows(rng, x):
    idx = np.argsort(rng.random(x.shape), axis=1)
    return np.take_along_axis(x, idx, axis=1)


def copula_conditional(rng, n):
    """ESKI: x_i ~ U[0,2/3], x_j | x_i ~ U[lo,hi], x_k = kalan (blotto_copula.py)."""
    xi = rng.uniform(0, MX3, n)
    k = 1 - xi
    lo = np.maximum(0, k - MX3)
    hi = np.minimum(MX3, k)
    xj = rng.uniform(lo, hi)
    return _shuffle_rows(rng, np.stack([xi, xj, k - xj], 1))


def heuristic_weight(x):
    """ESKI sampler'in kabul agirligi w/23, w = (1/(L1 L2 L3))^1.2 (elle ayarlanmis sabitler)."""
    L = np.where(x <= 1 / 3, 1 / 3 + x, 1 - x)
    return (1.0 / L.prod(-1)) ** 1.2 / 23.0


def gross_heuristic(rng, n):
    """ESKI: blotto_copula.sample_gross_optimal birebir (vektorize)."""
    out, got = [], 0
    while got < n:
        x = hexagon_rejection(rng, min(4 * n + 16, 1_000_000))
        x = x[rng.random(len(x)) < heuristic_weight(x)]
        out.append(x)
        got += len(x)
    return _shuffle_rows(rng, np.vstack(out)[:n])


# Duzlem x1+x2+x3=0 icin ortonormal taban
_E1 = np.array([1.0, -1.0, 0.0]) / np.sqrt(2.0)
_E2 = np.array([1.0, 1.0, -2.0]) / np.sqrt(6.0)


def gross_exact_k3(rng, n):
    """KESIN Gross (K=3): birim kureden duzgun nokta -> simpleks duzlemine dik izdusum,
    ic teget cember yaricapi 1/sqrt(6) ile olceklenir. Archimedes sapka-kutusu teoremi geregi
    her x_i ~ U[0, 2/3] (kanit: docs/PROOFS.md, Teorem 2)."""
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return 1 / 3 + (v[:, :1] * _E1 + v[:, 1:2] * _E2) / np.sqrt(6.0)


def uniform_marginal_general(rng, n, K):
    """KESIN, her K>=2 icin: her cephe marjinali U[0, 2/K], toplam tam 1.
    Cift K: cephe ciftleri (U, 2/K - U). Tek K>=3: bir uclu blok = gross_exact_k3 * 3/K,
    kalanlar ciftler. Son olarak cephe sirasi rastgele permute edilir (degistirilebilirlik)."""
    if K < 2:
        raise ValueError("K >= 2 olmali")
    cols = []
    m = K
    if K % 2 == 1:
        cols.append(gross_exact_k3(rng, n) * (3.0 / K))
        m -= 3
    for _ in range(m // 2):
        u = rng.uniform(0, 2.0 / K, (n, 1))
        cols.append(np.hstack([u, 2.0 / K - u]))
    return _shuffle_rows(rng, np.hstack(cols))


LEGACY_K3 = {
    "hexagon_rejection": hexagon_rejection,
    "copula_conditional": copula_conditional,
    "gross_heuristic": gross_heuristic,
    "gross_exact_k3": gross_exact_k3,
}

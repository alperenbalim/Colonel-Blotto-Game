"""K=3 surekli Blotto: Monte Carlo'suz, analitik/sayisal-kesin somurulebilirlik.

Temel (docs/PROOFS.md, Lemma 1 ve Teorem 1):
  Butceler esit (=1) ve K=3 iken, berabere cephe olasiligi 0 olan her karma strateji X icin
  saf sapma y'nin cogunluk-kurali getirisi
        u_maj(y, X) = sum_i (2 F_i(y_i) - 1) = 2 * sum_i F_i(y_i) - 3,
  ve toplam-kurali (normalize, (s1-s2)/K) getirisi u_add = u_maj / 3.
  Yani somurulebilirlik YALNIZCA marjinal dagilimlara baglidir:
        expl_maj(X) = max_{y in simpleks} 2 * sum_i F_i(y_i) - 3.
"""
import numpy as np
from scipy.optimize import minimize

from .samplers import heuristic_weight

# ---------------------------------------------------------------- marjinal CDF'ler


def F_exact(t):
    """U[0,2/3] CDF (gross_exact_k3)."""
    return np.clip(1.5 * np.asarray(t, float), 0.0, 1.0)


def F_hexagon(t):
    """Altigen-uzeri 2B duzgun dagilimin marjinal CDF'i (kapali form).
    Yogunluk f(t) = 3(1/3 + t) [0,1/3]; 3(1 - t) [1/3, 2/3]."""
    t = np.clip(np.asarray(t, float), 0.0, 2 / 3)
    lo = 3 * (t / 3 + t ** 2 / 2)
    hi = 0.5 + 3 * (t - t ** 2 / 2 - 5 / 18)
    return np.where(t <= 1 / 3, lo, hi)


def _gl(n=64):
    x, w = np.polynomial.legendre.leggauss(n)
    return x, w


def _make_F_copula(n_s=40_000, n_t=8_001):
    """F(t) = (1/3) U[0,2/3]-CDF + (2/3) G(t),  G(t) = (3/2) int_0^{2/3} clip((t-lo)/(hi-lo),0,1) ds.
    G ince t-izgarasinda orta nokta kuraliyla hesaplanir, aradegerleme dogrusal (hata < 1e-7)."""
    s = (np.arange(n_s) + 0.5) / n_s * (2 / 3)
    lo = np.maximum(0, 1 / 3 - s)
    ln = np.minimum(2 / 3, 1 - s) - lo
    ts = np.linspace(0, 2 / 3, n_t)
    G = np.array([np.clip((tk - lo) / ln, 0, 1).mean() for tk in ts])
    Fg = np.clip(1.5 * ts, 0, 1) / 3 + 2 / 3 * G
    return lambda t: np.interp(np.asarray(t, float), ts, Fg, left=0.0, right=1.0)


def _make_F_heuristic(n_t=20_001, n_gl=48):
    """Yogunluk (altigen uzerinde) ~ heuristic_weight(x) (<= 1 oldugu testte dogrulanir).
    f(t) ~ int h(t, s, 1-t-s) ds; s-araligi kirilma noktalarinda (L'nin x=1/3 kinki) bolunur."""
    gx, gw = _gl(n_gl)
    ts = np.linspace(0, 2 / 3, n_t)
    dens = np.zeros(n_t)
    for k, t in enumerate(ts):
        a, b = max(0.0, 1 / 3 - t), min(2 / 3, 1 - t)
        if b <= a:
            continue
        bps = sorted({a, b, *[p for p in (1 / 3, 2 / 3 - t) if a < p < b]})
        tot = 0.0
        for p, q in zip(bps[:-1], bps[1:]):
            s = 0.5 * (q - p) * gx + 0.5 * (q + p)
            x = np.stack([np.full_like(s, t), s, 1 - t - s], 1)
            tot += 0.5 * (q - p) * (gw * heuristic_weight(x)).sum()
        dens[k] = tot
    cdf = np.concatenate([[0], np.cumsum(0.5 * (dens[1:] + dens[:-1]) * np.diff(ts))])
    cdf /= cdf[-1]
    return lambda t: np.interp(np.asarray(t, float), ts, cdf, left=0.0, right=1.0)


_CACHE = {}


def marginal_cdf(name):
    if name not in _CACHE:
        _CACHE[name] = {
            "gross_exact_k3": lambda: F_exact,
            "hexagon_rejection": lambda: F_hexagon,
            "copula_conditional": _make_F_copula,
            "gross_heuristic": _make_F_heuristic,
        }[name]()
    return _CACHE[name]


# ---------------------------------------------------------------- somurulebilirlik


def payoff_maj(F, y):
    y = np.atleast_2d(y)
    return 2 * F(y.ravel()).reshape(y.shape).sum(1) - 3


def exploitability_k3(F, grid_step=1 / 600, n_refine=25):
    """max_{y in simpleks} 2*sum F(y_i) - 3. Izgara + yerel iyilestirme (Nelder-Mead)."""
    n = int(round(1 / grid_step))
    i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
    m = i + j <= n
    Y = np.stack([i[m], j[m], n - i[m] - j[m]], 1) / n
    # F ayni (degistirilebilir stratejiler); izgarada degerlendir
    Fg = F(np.arange(n + 1) / n)
    vals = 2 * Fg[(Y * n).round().astype(int)].sum(1) - 3
    order = np.argsort(vals)[::-1][:n_refine]
    best_v, best_y = vals[order[0]], Y[order[0]]

    def neg(z):
        y = np.array([z[0], z[1], 1 - z[0] - z[1]])
        if (y < 0).any():
            return 10.0
        return -payoff_maj(F, y)[0]

    for k in order:
        r = minimize(neg, Y[k][:2], method="Nelder-Mead",
                     options=dict(xatol=1e-10, fatol=1e-12, maxiter=4000))
        if -r.fun > best_v:
            best_v = -r.fun
            best_y = np.array([r.x[0], r.x[1], 1 - r.x[0] - r.x[1]])
    return float(best_v), best_y

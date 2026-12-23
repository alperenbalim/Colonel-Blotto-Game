"""Surekli stratejiler icin HELD-OUT Monte Carlo en-iyi-tepki (best response) aramasi.

Neden held-out? Bir aday kumesinin en iyisini AYNI orneklemle hem secip hem olcmek,
'maksimumun yukari sapmasi' (winner's curse) yuzunden somurulebilirligi sistematik olarak
abartir (ilk denetimde Gross-kesin icin +0.018 gorulmesinin sebebi). Burada:
  1) eleme orneklemi A ile adaylar puanlanir ve yerel olarak iyilestirilir,
  2) en iyi k aday BAGIMSIZ orneklem B ile yeniden olculur,
  3) Bonferroni duzeltmeli %95 alt sinir raporlanir.
Sonuc, somurulebilirlik icin istatistiksel olarak gecerli bir ALT SINIRdir (aday kumesi sonlu
oldugu icin ust sinir degildir; ust sinir icin analitik kanit veya kesin LP gerekir).
"""
import numpy as np
from scipy.stats import norm


def payoff(Y, X, rule, chunk=2_000_000):
    """Her saf sapma Y[j] icin ort_i u(Y[j], X[i]) ve standart hata."""
    K = X.shape[1]
    Y = np.atleast_2d(Y)
    means, ses = np.empty(len(Y)), np.empty(len(Y))
    step = max(1, chunk // len(X))
    for a in range(0, len(Y), step):
        d = np.sign(Y[a:a + step, None, :] - X[None]).sum(2)
        u = np.sign(d) if rule == "maj" else d / K
        means[a:a + step] = u.mean(1)
        ses[a:a + step] = u.std(1, ddof=1) / np.sqrt(len(X))
    return means, ses


def _candidates(rng, K, n_random):
    C = []
    if K == 3:
        n = 200
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
        m = i + j <= n
        C.append(np.stack([i[m], j[m], n - i[m] - j[m]], 1) / n)
    for alpha in (1.0, 0.5, 0.2):
        C.append(rng.dirichlet([alpha] * K, n_random))
    for m in range(1, K + 1):  # m cepheye esit, digerleri 0 (+ kucuk kaymalar)
        base = np.zeros(K)
        base[:m] = 1.0 / m
        C.append(base[None])
        jit = base + rng.normal(0, 0.03, (200, K)) * (base > 0)
        jit = np.clip(jit, 0, None)
        C.append(jit / jit.sum(1, keepdims=True))
    C = -np.sort(-np.vstack(C), axis=1)  # X degistirilebilir => y'yi siralamak kayipsiz
    return np.unique(C.round(6), axis=0)


def best_response_search(sampler, K, rule, rng, n_screen=20_000, n_refine=200_000,
                         n_eval=2_000_000, n_random=3000, top=20, hill_steps=300):
    XA = sampler(rng, n_screen)
    cand = _candidates(rng, K, n_random)
    m, _ = payoff(cand, XA, rule)
    pool = cand[np.argsort(m)[::-1][:100]]
    XR = sampler(rng, n_refine)
    m, _ = payoff(pool, XR, rule)
    # stokastik tepe tirmanma (eleme orneklemi XR uzerinde)
    best = list(zip(m, pool))
    best.sort(key=lambda z: -z[0])
    refined = []
    for v, y in best[:top]:
        cur_v, cur = v, y.copy()
        for s in range(hill_steps):
            scale = 0.05 * (1 - s / hill_steps) + 0.002
            prop = np.clip(cur + rng.normal(0, scale, K), 0, None)
            prop = -np.sort(-prop / prop.sum())
            pv, _ = payoff(prop, XR[:50_000], rule)
            if pv[0] > cur_v:
                cur_v, cur = pv[0], prop
        refined.append(cur)
    finals = np.vstack([np.vstack(refined), np.vstack([y for _, y in best[:top]])])
    XB = sampler(rng, n_eval)  # BAGIMSIZ degerlendirme orneklemi
    mB, seB = payoff(finals, XB, rule)
    k = int(np.argmax(mB))
    z = norm.ppf(1 - 0.05 / len(finals))
    return dict(y=finals[k], est=float(mB[k]), se=float(seB[k]),
                lower95_bonf=float(mB[k] - z * seB[k]), n_eval=n_eval, n_candidates=len(cand))

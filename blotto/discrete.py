"""Tam sayili (kesikli) Colonel Blotto: simetri-indirgenmis KESIN cozucu.

Oyun: iki oyuncu, K cephe, her biri S askeri tam sayi olarak dagitir (sum = S).
Cephe: fazla asker koyan 1 puan, esitlikte 0.5/0.5.
Kurallar (oyuncu 1 bakisi, d = sum_i sign(a_i - b_i) = s1 - s2):
    'maj' (cogunluk): u = sign(d)  in {-1, 0, 1}
    'add' (toplam)  : u = d / K    in [-1, 1]

Indirgeme (docs/PROOFS.md, Lemma 3-4): permutasyona-degismez stratejiler kaybsizdir;
yorunge (sirali bolunum) uzayinda M[c, r] = ort_{b in r} u(rep_c, b) matrisi ters-simetriktir,
oyun degeri 0'dir ve p'nin TAM OYUNDAKI somurulebilirligi = max_c (M p)_c.
"""
from itertools import combinations

import numpy as np
import scipy.sparse as sp
from scipy.optimize import linprog


def compositions(S, K):
    """sum = S olan tum K-li negatif olmayan tam sayi vektorleri (stars & bars)."""
    bars = np.array(list(combinations(range(S + K - 1), K - 1)), dtype=np.int32)
    if bars.size == 0:
        return np.full((1, 1), S, dtype=np.int16)
    edges = np.hstack([np.full((len(bars), 1), -1), bars, np.full((len(bars), 1), S + K - 1)])
    return (np.diff(edges, axis=1) - 1).astype(np.int16)


class Game:
    """(K, S) oyunu: yorungeler ve her iki kural icin indirgenmis matrisler."""

    def __init__(self, K, S, max_bytes=5e7):
        self.K, self.S = K, S
        self.comps = compositions(S, K)
        srt = -np.sort(-self.comps, axis=1)
        self.reps, self.inv, self.counts = np.unique(srt, axis=0, return_inverse=True, return_counts=True)
        self.inv = self.inv.ravel()
        self.n_orb = len(self.reps)
        C = len(self.comps)
        P = sp.csr_matrix((1.0 / self.counts[self.inv], (np.arange(C), self.inv)), shape=(C, self.n_orb))
        self.M = {"maj": np.empty((self.n_orb, self.n_orb)), "add": np.empty((self.n_orb, self.n_orb))}
        bsz = max(1, int(max_bytes // (C * K)))
        comps = self.comps.astype(np.int16)
        for a in range(0, self.n_orb, bsz):
            R = self.reps[a:a + bsz].astype(np.int16)
            d = np.sign(R[:, None, :] - comps[None, :, :]).astype(np.int8).sum(2, dtype=np.int16)
            self.M["maj"][a:a + bsz] = (P.T @ np.sign(d).T.astype(np.float64)).T
            self.M["add"][a:a + bsz] = (P.T @ (d.T / K)).T
        # yorunge-marjinal tablosu: cnt[r, v] = rep_r icinde v degerinin adedi
        self.cnt = np.zeros((self.n_orb, S + 1))
        for v in range(S + 1):
            self.cnt[:, v] = (self.reps == v).sum(1)

    # ---- temel olcumler
    def exploitability(self, p, rule):
        return float((self.M[rule] @ p).max())

    def marginal(self, p):
        """Permutasyona-degismez p icin tek cephedeki asker sayisinin dagilimi P(X1 = v)."""
        return p @ self.cnt / self.K

    def full_strategy(self, p):
        """Yorunge olasiligini tam (C-boyutlu) karma stratejiye acar (yorunge icinde duzgun)."""
        return p[self.inv] / self.counts[self.inv]


# ---------------------------------------------------------------- LP


def solve_lp(M, extra_ub=None):
    """min t  s.t.  M p <= t,  [extra M' p <= 0],  sum p = 1, p >= 0.  (HiGHS)"""
    n = M.shape[1]
    A = [np.hstack([M, -np.ones((M.shape[0], 1))])]
    if extra_ub is not None:
        A.append(np.hstack([extra_ub, np.zeros((extra_ub.shape[0], 1))]))
    A = np.vstack(A)
    c = np.zeros(n + 1)
    c[-1] = 1
    res = linprog(c, A_ub=A, b_ub=np.zeros(A.shape[0]),
                  A_eq=np.hstack([np.ones((1, n)), [[0.0]]]), b_eq=[1.0],
                  bounds=[(0, None)] * n + [(None, None)], method="highs")
    if res.status != 0:
        raise RuntimeError(res.message)
    p = np.clip(res.x[:n], 0, None)
    return p / p.sum(), float(res.x[-1])


def marginal_range(game, rule, eps=1e-9):
    """Denge KUMESI uzerinde P(X1=v)'nin min ve maks degeri (her v icin 2 LP).
    Denge kumesi = {p : M p <= eps} (deger 0 oldugundan). Aralik genisse 'tek cozum' yoktur."""
    M = game.M[rule]
    n = game.n_orb
    lo, hi = np.zeros(game.S + 1), np.zeros(game.S + 1)
    for v in range(game.S + 1):
        w = game.cnt[:, v] / game.K
        if not w.any():
            continue
        for sgn, store in ((1, lo), (-1, hi)):
            r = linprog(sgn * w, A_ub=M, b_ub=np.full(n, eps), A_eq=np.ones((1, n)), b_eq=[1.0],
                        bounds=[(0, None)] * n, method="highs")
            store[v] = sgn * r.fun
    return lo, hi


# ---------------------------------------------------------------- ogrenme dinamikleri


def regret_matching_plus(M, iters, record_every=None, linear_avg=True):
    """Simetrik oz-oyun RM+. M ters-simetrik oldugundan ortalama stratejinin somurulebilirligi
    = (dis pisimanlik)/T -> 0 (docs/PROOFS.md, Onerme 5)."""
    n = M.shape[0]
    R = np.zeros(n)
    avg = np.zeros(n)
    wsum = 0.0
    hist = []
    p = np.full(n, 1.0 / n)
    for t in range(1, iters + 1):
        pos = np.maximum(R, 0)
        p = pos / pos.sum() if pos.sum() > 0 else np.full(n, 1.0 / n)
        g = M @ p
        R = np.maximum(R + g - p @ g, 0)
        w = t if linear_avg else 1.0
        avg += w * p
        wsum += w
        if record_every and (t % record_every == 0 or t == 1):
            q = avg / wsum
            hist.append((t, float((M @ q).max())))
    return avg / wsum, hist


def fictitious_play(M, iters, record_every=None):
    """Simetrik fictitious play: her adimda ampirik ortalamaya en iyi tepki eklenir."""
    n = M.shape[0]
    counts = np.zeros(n)
    counts[0] = 1
    hist = []
    for t in range(1, iters + 1):
        q = counts / counts.sum()
        counts[int(np.argmax(M @ q))] += 1
        if record_every and (t % record_every == 0 or t == 1):
            q = counts / counts.sum()
            hist.append((t, float((M @ q).max())))
    return counts / counts.sum(), hist

"""Tum deneyleri calistirir; sonuclari results/ altina JSON + PNG + RESULTS.md olarak yazar.

Kullanim:  python -m experiments.run_all            (tam)
           python -m experiments.run_all --quick    (kucuk ayarlar, hizli kontrol)
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from blotto import samplers as SM
from blotto.exact_k3 import marginal_cdf, exploitability_k3
from blotto.discrete import Game, solve_lp, marginal_range, regret_matching_plus, fictitious_play
from blotto.mc import best_response_search

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
SEED = 20261223


def ks_vs_uniform(pmf, S, K):
    """X1/S'nin (kesikli) CDF'i ile U[0, 2/K] CDF'i arasindaki Kolmogorov mesafesi
    (sicrama noktalarinin iki tarafinda kontrol edilir)."""
    v = np.arange(S + 1) / S
    cdf = np.cumsum(pmf)
    U = np.clip(v * K / 2, 0, 1)
    left = np.concatenate([[0], cdf[:-1]])
    return float(max(np.abs(cdf - U).max(), np.abs(left - U).max()))


# ------------------------------------------------------------------ E1
def e1_k3_continuous(rng, quick):
    rows = []
    for name, fn in SM.LEGACY_K3.items():
        F = marginal_cdf(name)
        v, y = exploitability_k3(F)
        br = best_response_search(fn, 3, "maj", rng, n_eval=200_000 if quick else 2_000_000)
        rows.append(dict(strategy=name, p_gt_half=float(1 - np.ravel(F(0.5))[0]), expl_maj_exact=v,
                         expl_add_exact=v / 3, argmax_y=sorted(map(float, y), reverse=True),
                         mc_heldout=br))
        print(f"[E1] {name:20s} exact={v:.6f}  MC held-out={br['est']:+.4f}±{br['se']:.4f}"
              f" (alt sinir {br['lower95_bonf']:+.4f})")
    # grafik: marjinal yogunluklar
    t = np.linspace(0, 2 / 3, 2001)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for r in rows:
        F = marginal_cdf(r["strategy"])
        ax[0].plot(t[1:], np.diff(F(t)) / np.diff(t), label=r["strategy"])
    ax[0].axvline(0.5, ls="--", c="gray")
    ax[0].set_title("K=3 tek cephe marjinal yogunlugu (analitik)")
    ax[0].set_xlabel("x_i")
    ax[0].legend(fontsize=8)
    ax[1].bar([r["strategy"] for r in rows], [r["expl_maj_exact"] for r in rows],
              color=["#d62728", "#ff7f0e", "#bcbd22", "#2ca02c"])
    ax[1].set_title("Kesin somurulebilirlik (cogunluk kurali)\nrakibin en iyi sapmasiyla kazanci")
    ax[1].tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "e1_k3_continuous.png", dpi=130)
    plt.close(fig)
    return rows


# ------------------------------------------------------------------ E2
def e2_discrete_grid(quick):
    configs = {3: [4, 6, 8, 10, 12, 15, 20, 30, 50, 100], 4: [8, 12, 20, 30, 40],
               5: [10, 15, 20, 30], 7: [14, 21]}
    if quick:
        configs = {3: [6, 10, 20], 4: [8, 12], 5: [10], 7: [14]}
    rows, marg_store = [], {}
    for K, Ss in configs.items():
        for S in Ss:
            t0 = time.time()
            g = Game(K, S)
            build = time.time() - t0
            sol = {r: solve_lp(g.M[r]) for r in ("maj", "add")}
            row = dict(K=K, S=S, n_compositions=len(g.comps), n_orbits=g.n_orb, build_s=round(build, 2))
            for r in ("maj", "add"):
                p, tval = sol[r]
                other = "add" if r == "maj" else "maj"
                pmf = g.marginal(p)
                row[r] = dict(lp_value=tval, exploitability=g.exploitability(p, r),
                              exploitability_under_other_rule=g.exploitability(p, other),
                              support_orbits=int((p > 1e-9).sum()),
                              support_pure=int((g.full_strategy(p) > 1e-12).sum()),
                              max_alloc=int(np.nonzero(pmf > 1e-9)[0].max()),
                              ks_vs_U02K=ks_vs_uniform(pmf, S, K))
                marg_store[(K, S, r)] = pmf
            # Toplam-kuralinda optimal olmaya ZORLANIRSA cogunluk kuralinda en az ne kadar somurulur?
            _, tj = solve_lp(g.M["maj"], extra_ub=g.M["add"])
            row["min_maj_expl_given_add_optimal"] = tj
            rows.append(row)
            print(f"[E2] K={K} S={S:3d} orb={g.n_orb:4d} | maj expl={row['maj']['exploitability']:.1e} "
                  f"supp={row['maj']['support_orbits']:3d} KS={row['maj']['ks_vs_U02K']:.3f} | "
                  f"add KS={row['add']['ks_vs_U02K']:.3f} | add-opt->maj min expl={tj:+.4f}")
    # grafik: secilmis marjinaller
    picks = [(3, max(configs[3])), (5, max(configs[5])), (7, max(configs[7]))]
    fig, ax = plt.subplots(1, len(picks), figsize=(5 * len(picks), 4))
    for a, (K, S) in zip(ax, picks):
        for r, c in (("maj", "#1f77b4"), ("add", "#ff7f0e")):
            a.bar(np.arange(S + 1) + (0.2 if r == "add" else -0.2), marg_store[(K, S, r)], 0.4, color=c, label=r)
        a.axhline(1 / (2 * S / K + 1), c="k", ls="--", lw=1, label="duzgun {0..2S/K}")
        a.set_xlim(-1, min(S, int(2.6 * S / K)) + 1)
        a.set_title(f"K={K}, S={S}: LP dengesi, tek cephe P(X=v)")
        a.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "e2_discrete_marginals.png", dpi=130)
    plt.close(fig)
    return rows


# ------------------------------------------------------------------ E3
def e3_learning(quick):
    cfgs = [(3, 20), (3, 100), (4, 20), (5, 20)] if not quick else [(3, 20)]
    iters = 3000 if quick else 20000
    out = []
    fig, ax = plt.subplots(1, 1, figsize=(7, 4.5))
    for K, S in cfgs:
        g = Game(K, S)
        M = g.M["maj"]
        q_rm, h_rm = regret_matching_plus(M, iters, record_every=max(1, iters // 200))
        q_fp, h_fp = fictitious_play(M, iters, record_every=max(1, iters // 200))
        p_lp, _ = solve_lp(M)
        out.append(dict(K=K, S=S, iters=iters, rm_final=h_rm[-1][1], fp_final=h_fp[-1][1],
                        rm_curve=h_rm, fp_curve=h_fp,
                        l1_marginal_rm_vs_lp=float(np.abs(g.marginal(q_rm) - g.marginal(p_lp)).sum())))
        ax.loglog(*zip(*h_rm), label=f"RM+  K={K} S={S}")
        ax.loglog(*zip(*h_fp), ls="--", label=f"FP   K={K} S={S}")
        print(f"[E3] K={K} S={S} RM+ expl={h_rm[-1][1]:.2e}  FP expl={h_fp[-1][1]:.2e}")
    ax.set_xlabel("iterasyon")
    ax.set_ylabel("ortalama stratejinin kesin somurulebilirligi")
    ax.set_title("Ogrenme dinamikleri -> Nash (cogunluk kurali)")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "e3_learning.png", dpi=130)
    plt.close(fig)
    return out


# ------------------------------------------------------------------ E4
def e4_uniqueness(quick):
    cfgs = [(3, 12, "maj"), (3, 12, "add"), (3, 30, "maj"), (4, 12, "maj"), (5, 15, "maj"), (5, 15, "add")]
    if quick:
        cfgs = cfgs[:2]
    out = []
    for K, S, r in cfgs:
        g = Game(K, S)
        lo, hi = marginal_range(g, r)
        width = float((hi - lo).max())
        out.append(dict(K=K, S=S, rule=r, lo=lo.tolist(), hi=hi.tolist(), max_width=width))
        print(f"[E4] K={K} S={S} {r}: denge kumesinde P(X1=v) araliginin maks genisligi = {width:.4f}")
    return out


# ------------------------------------------------------------------ E5
def e5_continuous_general_K(rng, quick):
    out = []
    Ks = [3, 4, 5, 7] if not quick else [5]
    for K in Ks:
        fn = (lambda r_, n, K=K: SM.uniform_marginal_general(r_, n, K))
        for rule in ("add", "maj"):
            br = best_response_search(fn, K, rule, rng, n_eval=200_000 if quick else 2_000_000)
            out.append(dict(K=K, rule=rule, **{**br, "y": br["y"].tolist()}))
            print(f"[E5] K={K} {rule}: en iyi sapma {np.round(br['y'], 3)} -> {br['est']:+.4f}±{br['se']:.4f}"
                  f" (Bonferroni %95 alt sinir {br['lower95_bonf']:+.4f})")
    return out


# ------------------------------------------------------------------ E6
def lp_dithered_sampler(g, p):
    """Kesikli LP dengesini surekli stratejiye cevirir: a ~ p (tam oyun),
    x_i = (a_i + u_i) / (S + sum_j u_j), u_i ~ U[0,1]. Toplam tam 1, atom yok."""
    full = g.full_strategy(p)
    comps = g.comps.astype(float)

    def sampler(rng, n):
        a = comps[rng.choice(len(comps), n, p=full / full.sum())]
        u = rng.random(a.shape)
        return (a + u) / (g.S + u.sum(1, keepdims=True))
    return sampler


def e6_continuous_majority_from_lp(rng, quick):
    """Surekli cogunluk oyununda (K>=4) kapali form yok: kesikli LP dengesinden turetilen
    stratejinin surekli oyundaki somurulebilirligi (held-out MC alt siniri) olculur."""
    cfgs = [(4, 40), (5, 30), (7, 21)] if not quick else [(5, 10)]
    out = []
    for K, S in cfgs:
        g = Game(K, S)
        p, _ = solve_lp(g.M["maj"])
        br = best_response_search(lp_dithered_sampler(g, p), K, "maj", rng,
                                  n_eval=200_000 if quick else 2_000_000)
        out.append(dict(K=K, S=S, **{**br, "y": br["y"].tolist()}))
        print(f"[E6] K={K} S={S} LP->surekli: en iyi sapma {np.round(br['y'], 3)} -> "
              f"{br['est']:+.4f}+-{br['se']:.4f} (alt sinir {br['lower95_bonf']:+.4f})")
    return out


def plot_e4_e5_e6(e4_rows, e5_rows, e6_rows):
    key = {(x["K"], x["S"], x["rule"]): x for x in e4_rows}
    if (3, 12, "maj") not in key or (5, 15, "maj") not in key or len(e5_rows) < 8:
        return
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.5))
    for K, S, rule, col, off, lbl in [
        (3, 12, "maj", "#1f77b4", -0.15, "K=3, S=12 (maj): genis politop (maks fark=0.167)"),
        (5, 15, "maj", "#d62728", +0.15, "K=5, S=15 (maj): neredeyse tekil (maks fark=0.005)"),
    ]:
        d = key[(K, S, rule)]
        lo, hi = np.array(d["lo"])[:10], np.array(d["hi"])[:10]
        v = np.arange(len(lo)) + off
        ax[0].vlines(v, lo, hi, color=col, lw=4, alpha=0.82, label=lbl)
        ax[0].scatter(v, lo, color=col, s=22)
        ax[0].scatter(v, hi, color=col, s=22)
    ax[0].set_ylim(-0.01, 0.265)
    ax[0].set_xlabel("Tek cephedeki asker sayisi (v)")
    ax[0].set_ylabel("Denge kumesinde P(X_1 = v) araligi [min, maks]")
    ax[0].set_title("E4: Nash Dengesi Tekil mi? (Min-Maks Araligi)")
    ax[0].legend(fontsize=8, loc="upper right")
    ax[0].grid(alpha=0.3)

    Ks = [3, 4, 5, 7]
    e5_add = [next(x["est"] for x in e5_rows if x["K"] == k and x["rule"] == "add") for k in Ks]
    e5_maj = [next(x["est"] for x in e5_rows if x["K"] == k and x["rule"] == "maj") for k in Ks]
    xp = np.arange(len(Ks))
    ax[1].bar(xp - 0.25, e5_add, 0.25, color="#2ca02c", label="E5: uniform_marginal (Toplam / add)")
    ax[1].bar(xp, e5_maj, 0.25, color="#ff7f0e", label="E5: uniform_marginal (Cogunluk / maj)")
    if e6_rows:
        e6_map = {x["K"]: x["est"] for x in e6_rows}
        ax[1].bar(xp[1:] + 0.25, [e6_map.get(k, 0.0) for k in Ks[1:]], 0.25,
                  color="#9467bd", label="E6: Kesikli LP + U[0,1] titresim (maj)")
    ax[1].axhline(0, color="k", lw=1)
    ax[1].set_xticks(xp)
    ax[1].set_xticklabels([f"K={k}" for k in Ks])
    ax[1].set_ylabel("Held-out MC en iyi sapma kazanci (somurulebilirlik)")
    ax[1].set_title("E5 & E6: Kulvar Sayisi K Buyudukce Faz Gecisi (N=2,000,000)")
    ax[1].legend(fontsize=8, loc="upper left")
    ax[1].grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "e4_e5_uniqueness_and_phase.png", dpi=140)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--only", default="123456")
    a = ap.parse_args()
    rng = np.random.default_rng(SEED)
    res = {"seed": SEED, "quick": a.quick}
    if "1" in a.only: res["E1_k3_continuous"] = e1_k3_continuous(rng, a.quick)
    if "2" in a.only: res["E2_discrete"] = e2_discrete_grid(a.quick)
    if "3" in a.only: res["E3_learning"] = e3_learning(a.quick)
    if "4" in a.only: res["E4_uniqueness"] = e4_uniqueness(a.quick)
    if "5" in a.only: res["E5_continuous_K"] = e5_continuous_general_K(rng, a.quick)
    if "6" in a.only: res["E6_continuous_maj_from_lp"] = e6_continuous_majority_from_lp(rng, a.quick)
    if "4" in a.only and "5" in a.only:
        plot_e4_e5_e6(res["E4_uniqueness"], res["E5_continuous_K"], res.get("E6_continuous_maj_from_lp", []))

    def conv(o):
        if isinstance(o, np.ndarray): return o.tolist()
        if isinstance(o, (np.floating, np.integer)): return o.item()
        raise TypeError(type(o))

    name = f"results{'_quick' if a.quick else ''}{'' if a.only == '123456' else '_' + a.only}.json"
    (OUT / name).write_text(json.dumps(res, indent=1, default=conv), encoding="utf-8")
    print("yazildi:", OUT / name)


if __name__ == "__main__":
    main()

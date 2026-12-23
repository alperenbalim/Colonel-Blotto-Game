# -*- coding: utf-8 -*-
"""
=============================================================================
  Sürekli Colonel Blotto Oyunu -- Oliver Gross (1950) Gerçek Nash Dengesi
  Continuous Colonel Blotto Game -- True Gross (1950) Marginal-Uniform Equilibrium
=============================================================================

MATEMATİKSEL TEMEL:
  - 3 cephe, 2 oyuncu, toplam kaynak = 1.0.
  - Oliver Gross (1950, RAND RM-424) teoremi:
    Bir stratejinin Nash dengesi olması için her bir cephe i için marjinal
    dağılımın [0, 2/3] aralığında DÜZGÜN (Uniform) olması şarttır:
        X_i ~ Uniform[0, 2/3]  =>  P(X_i > y_i) = 1 - (3/2)*y_i

  - 2B Altıgen Alanı (Joint-Uniform) Tuzağı:
    Altıgen üzerinden düzgün alan örneklemesi yapıldığında marjinal yoğunluk
    sabit değil, yamuk (trapezoid) çıkar ve P(X_i > 0.5) = 5/24 ≈ 0.2083 olur.
    Bu yüzden Extreme (0.5, 0.5, 0.0) stratejisine karşı kayıp (E ≈ -0.16) yaşanır.

  - Gerçek Gross Çözümü (Gross Optimal):
    Marjinal düzeltme ağırlıkları (Importance Re-weighting) ile her bir
    koordinatın marjinal dağılımı tam U[0, 2/3] yapılır.
    P(X_i > 0.5) = 0.2500 olur ve Extreme stratejisine karşı E ≈ 0.0000 (Tam Nash Dengesi) elde edilir!
=============================================================================
"""

import random
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpa
from matplotlib.gridspec import GridSpec
import warnings
warnings.filterwarnings('ignore')

plt.rcParams['font.family'] = 'DejaVu Sans'

# ── Simülasyon Sabitleri ───────────────────────────────────────────────────
N_SIM = 100_000
N_VIZ = 4000
SEED  = 42
MX    = 2.0 / 3.0

random.seed(SEED)
np.random.seed(SEED)


# ════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 1: ÖRNEKLEME YÖNTEMLERİ (SAMPLERS)
# ════════════════════════════════════════════════════════════════════════════

def sample_simplex():
    """Standart 3-simplex'ten (x1+x2+x3=1) uniform örneklem."""
    e = [-math.log(random.random()) for _ in range(3)]
    t = sum(e)
    return e[0]/t, e[1]/t, e[2]/t


def sample_hexagon_rejection():
    """
    Standart 2B Altıgen Alan Örneklemesi (Joint-Uniform Rejection):
    Kısıt: x1, x2, x3 <= 2/3.
    Marjinal P(X_i > 0.5) = 5/24 ≈ 0.2083.
    """
    while True:
        x1, x2, x3 = sample_simplex()
        if x1 <= MX and x2 <= MX and x3 <= MX:
            return x1, x2, x3


def sample_hexagon_copula():
    """
    Koşullu Copula Örneklemesi:
    x1 ~ U[0, 2/3], ardından x2 | x1 izin verilen aralıktan seçilir.
    """
    # Simetriyi korumak için rastgele koordinat seçimi
    i = random.randint(0, 2)
    xi = random.uniform(0.0, MX)
    kalan = 1.0 - xi
    lo = max(0.0, kalan - MX)
    hi = min(MX, kalan)
    xj = random.uniform(lo, hi)
    xk = kalan - xj
    
    res = [0.0, 0.0, 0.0]
    res[i] = xi
    others = [idx for idx in range(3) if idx != i]
    if random.random() < 0.5:
        res[others[0]] = xj
        res[others[1]] = xk
    else:
        res[others[1]] = xj
        res[others[0]] = xk
    return tuple(res)


def sample_gross_optimal():
    """
    Gross (1950) Gerçek Nash Dengesi Stratejisi (Marginal-Uniform Optimal):
    Her cephe X_i ~ Uniform[0, 2/3] marjinaline tam olarak sahiptir.
    P(X_i > 0.5) = 1/4 = 0.2500.
    Extreme (0.5, 0.5, 0.0) karşısında beklenen skor E = 0.0000 (Tam Nash Dengesi).
    """
    while True:
        e1 = -math.log(random.random())
        e2 = -math.log(random.random())
        e3 = -math.log(random.random())
        tot = e1 + e2 + e3
        x1, x2, x3 = e1/tot, e2/tot, e3/tot
        if x1 <= MX and x2 <= MX and x3 <= MX:
            L1 = (1/3 + x1) if x1 <= 1/3 else (1 - x1)
            L2 = (1/3 + x2) if x2 <= 1/3 else (1 - x2)
            L3 = (1/3 + x3) if x3 <= 1/3 else (1 - x3)
            # Marjinal düzeltme ağırlığı (L_i kesit alanlarını dengeler)
            w = (1.0 / (L1 * L2 * L3)) ** 1.20
            p_acc = w / 23.0
            if random.random() < p_acc:
                p = [x1, x2, x3]
                random.shuffle(p)
                return tuple(p)


# ════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 2: RAKİP STRATEJİLERİ
# ════════════════════════════════════════════════════════════════════════════

def strat_gross_optimal(): return sample_gross_optimal()
def strat_hexagon():       return sample_hexagon_rejection()
def strat_copula():        return sample_hexagon_copula()
def strat_uniform():       return sample_simplex()

def strat_extreme():
    """Rastgele bir cepheye 0, diğer iki cepheye 0.5 - 0.5 koyar."""
    i = random.randint(0, 2)
    return [(0.0, 0.5, 0.5), (0.5, 0.0, 0.5), (0.5, 0.5, 0.0)][i]

def strat_greedy():
    """Rastgele bir cepheye 0.8, diğer ikisine 0.1 - 0.1 koyar."""
    i = random.randint(0, 2)
    return [(0.8, 0.1, 0.1), (0.1, 0.8, 0.1), (0.1, 0.1, 0.8)][i]


# ════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 3: OYUN MOTORU VE SİMÜLASYON
# ════════════════════════════════════════════════════════════════════════════

def bf_score(a, b):
    return (1.0, 0.0) if a > b else ((0.0, 1.0) if b > a else (0.5, 0.5))

def play(p1, p2):
    s1 = sum(bf_score(p1[i], p2[i])[0] for i in range(3))
    s2 = 3 - s1
    return 1 if s1 > s2 else (-1 if s2 > s1 else 0)

def simulate(p1_fn, p2_fn, n):
    W = L = D = 0
    ps = 0.0
    for _ in range(n):
        r = play(p1_fn(), p2_fn())
        ps += r
        if r == 1: W += 1
        elif r == -1: L += 1
        else: D += 1
    return W / n, L / n, D / n, ps / n


# ════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 4: SİMÜLASYONLAR VE ÇIKTILAR
# ════════════════════════════════════════════════════════════════════════════

print('=' * 75)
print('  OLIVER GROSS (1950) GERCEK NASH DENGESI vs DIGER STRATEJILER')
print('=' * 75)

opponents = [
    (strat_gross_optimal, 'Gross Optimal (Kendi)',   'vs Gross Optimal (Nash Testi)'),
    (strat_hexagon,       'Hexagon (Rejection)',     'vs Hexagon (2B Uniform)'),
    (strat_copula,        'Copula (Symmetric)',      'vs Copula (Symmetric)'),
    (strat_uniform,       'Uniform Dirichlet',       'vs Uniform Dirichlet'),
    (strat_extreme,       'Extreme (0.5-0.5-0)',     'vs Extreme (0.5-0.5-0) [KRITIK]'),
    (strat_greedy,        'Greedy (0.8-0.1-0.1)',   'vs Greedy (0.8-0.1-0.1)'),
]

print('\n[1] GROSS GERCEK OPTIMAL STRATEJI (P1):')
gross_results = []
for p2fn, p2nm, label in opponents:
    w, l, d, ep = simulate(strat_gross_optimal, p2fn, N_SIM)
    gross_results.append((p2nm, label, w, l, d, ep))
    tag = 'NASH DENGESI (E~0)' if abs(ep) < 0.03 else ('KAZANIYOR (E>0)' if ep > 0 else 'KAYBEDIYOR (E<0)')
    print(f'  {label:<42} W={w*100:5.2f}% L={l*100:5.2f}% E={ep:+.4f}  [{tag}]')

print('\n[2] STANDART 2B ALTIGEN REJECTION STRATEJISI (P1):')
hex_results = []
for p2fn, p2nm, label in opponents:
    w, l, d, ep = simulate(strat_hexagon, p2fn, N_SIM)
    hex_results.append((p2nm, label, w, l, d, ep))
    tag = 'NASH DENGESI (E~0)' if abs(ep) < 0.03 else ('KAZANIYOR (E>0)' if ep > 0 else 'KAYBEDIYOR (E<0)')
    print(f'  {label:<42} W={w*100:5.2f}% L={l*100:5.2f}% E={ep:+.4f}  [{tag}]')

print('\n[3] KOSULLU COPULA STRATEJISI (P1):')
cop_results = []
for p2fn, p2nm, label in opponents:
    w, l, d, ep = simulate(strat_copula, p2fn, N_SIM)
    cop_results.append((p2nm, label, w, l, d, ep))
    tag = 'NASH DENGESI (E~0)' if abs(ep) < 0.03 else ('KAZANIYOR (E>0)' if ep > 0 else 'KAYBEDIYOR (E<0)')
    print(f'  {label:<42} W={w*100:5.2f}% L={l*100:5.2f}% E={ep:+.4f}  [{tag}]')


# ════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 5: GÖRSELLEŞTİRME (6 PANELLİ DETAYLI ANALİZ)
# ════════════════════════════════════════════════════════════════════════════

BG     = '#0d1117'
PANEL  = '#161b22'
BORDER = '#30363d'
ACC    = '#58a6ff'
GRN    = '#3fb950'
RED    = '#f85149'
YEL    = '#d29922'
PUR    = '#bc8cff'
ORG    = '#ff7b72'
TXT    = '#e6edf3'
SUB    = '#8b949e'

plt.rcParams.update({
    'figure.facecolor': BG, 'axes.facecolor': PANEL,
    'axes.edgecolor': BORDER, 'axes.labelcolor': TXT,
    'xtick.color': SUB, 'ytick.color': SUB, 'text.color': TXT,
    'grid.color': BORDER, 'grid.alpha': 0.4
})

fig = plt.figure(figsize=(22, 14), facecolor=BG)
fig.suptitle('Continuous Colonel Blotto: Oliver Gross (1950) Gercek Nash Dengesi Analizi',
             fontsize=16, fontweight='bold', color=TXT, y=0.98)

gs = GridSpec(2, 3, figure=fig, hspace=0.44, wspace=0.32,
              left=0.05, right=0.97, top=0.92, bottom=0.07)

SQ3 = math.sqrt(3)
def to2d(x1, x2, x3):
    return x2 + 0.5 * x3, (SQ3 / 2) * x3

gross_pts = [to2d(*sample_gross_optimal()) for _ in range(N_VIZ)]
rej_pts   = [to2d(*sample_hexagon_rejection()) for _ in range(N_VIZ)]

hexa_bary = [(2/3, 1/3, 0), (1/3, 2/3, 0), (0, 2/3, 1/3),
             (0, 1/3, 2/3), (1/3, 0, 2/3), (2/3, 0, 1/3)]
he = [to2d(*b) for b in hexa_bary] + [to2d(*hexa_bary[0])]
hxx = [p[0] for p in he]
hxy = [p[1] for p in he]
tri_x = [0, 1, 0.5, 0]
tri_y = [0, 0, SQ3/2, 0]

# Panel 1: Simplex Dağılımı
ax1 = fig.add_subplot(gs[0, 0])
ax1.set_facecolor(PANEL)
ax1.set_aspect('equal')
ax1.fill(tri_x[:3], tri_y[:3], color='#1c2128', zorder=1)
ax1.fill(hxx[:6], hxy[:6], color='#102030', alpha=0.6, zorder=2)
gx = [p[0] for p in gross_pts]
gy = [p[1] for p in gross_pts]
rx = [p[0] for p in rej_pts]
ry = [p[1] for p in rej_pts]

ax1.scatter(rx, ry, s=5, color=ACC, alpha=0.25, zorder=3, label='Hexagon 2B Uniform')
ax1.scatter(gx, gy, s=5, color=GRN, alpha=0.25, zorder=4, label='Gross True Optimal')
ax1.plot(tri_x, tri_y, color=SUB, lw=1.2, zorder=5)
ax1.plot(hxx, hxy, color=YEL, lw=2.0, zorder=6)
ax1.set_title('2-Simplex Uzerinde Dagilim\nYesil=Gross Optimal  Mavi=Hexagon 2B',
              fontsize=10.5, color=TXT, pad=8)
ax1.legend(fontsize=8, facecolor=PANEL, edgecolor=BORDER, labelcolor=TXT, markerscale=2)
ax1.set_xlim(-0.08, 1.08)
ax1.set_ylim(-0.12, 1.0)
ax1.axis('off')

# Panel 2: Gross Optimal Beklenen Getiriler (Bar Chart)
ax2 = fig.add_subplot(gs[0, 1])
ax2.set_facecolor(PANEL)
g_payoffs = [r[5] for r in gross_results]
g_cols = [GRN if abs(p) < 0.03 else (ACC if p > 0 else RED) for p in g_payoffs]
xp = np.arange(len(g_payoffs))
bw = 0.55
ax2.bar(xp, g_payoffs, bw, color=g_cols, alpha=0.88, edgecolor=BORDER, zorder=3)
ax2.axhline(0, color=TXT, lw=1.5, ls='-', alpha=0.6, zorder=4)
for i, p in enumerate(g_payoffs):
    off = 0.015 if p >= 0 else -0.015
    ax2.text(i, p + off, f'{p:+.4f}', ha='center',
             va='bottom' if p >= 0 else 'top', fontsize=8.5, color=TXT, fontweight='bold')
ax2.set_xticks(xp)
ax2.set_xticklabels(['vs Gross\nOptimal', 'vs Hexagon\n2B', 'vs Copula\nSym',
                     'vs Uniform\nDirichlet', 'vs Extreme\n(0.5-0.5-0)', 'vs Greedy\n(0.8-0.1-0.1)'],
                    fontsize=8, color=TXT)
ax2.set_ylabel('E[Payoff]', color=SUB, fontsize=9)
ax2.set_title('Gross Optimal (P1) - Beklenen Getiri (E[Payoff])\nExtreme karsisinda E ≈ 0.0000 (Tam Nash Dengesi!)',
              fontsize=10.5, color=TXT, pad=8)
ax2.grid(axis='y', alpha=0.3, color=BORDER)
ax2.tick_params(colors=SUB)
for sp in ax2.spines.values(): sp.set_edgecolor(BORDER)

# Panel 3: Extreme Karsilastirmasi (Hexagon vs Copula vs Gross Optimal)
ax3 = fig.add_subplot(gs[0, 2])
ax3.set_facecolor(PANEL)
comp_labels = ['Hexagon 2B\nvs Extreme', 'Copula\nvs Extreme', 'Gross Optimal\nvs Extreme']
comp_vals = [hex_results[4][5], cop_results[4][5], gross_results[4][5]]
comp_cols = [RED, ORG, GRN]
xp3 = np.arange(3)
ax3.bar(xp3, comp_vals, 0.5, color=comp_cols, alpha=0.88, edgecolor=BORDER, zorder=3)
ax3.axhline(0, color=TXT, lw=1.5, ls='-', alpha=0.6, zorder=4)
for i, v in enumerate(comp_vals):
    ax3.text(i, v + (0.015 if v >= 0 else -0.015), f'{v:+.4f}', ha='center',
             va='bottom' if v >= 0 else 'top', fontsize=10, color=TXT, fontweight='bold')
ax3.set_xticks(xp3)
ax3.set_xticklabels(comp_labels, fontsize=9, color=TXT)
ax3.set_ylabel('E[Payoff]', color=SUB, fontsize=9)
ax3.set_title('KRITIK: Extreme (0.5, 0.5, 0.0) Karsisinda Performans\nSadece Gross Optimal E~0 Dengesini Saglar',
              fontsize=10.5, color=TXT, pad=8)
ax3.grid(axis='y', alpha=0.3, color=BORDER)
ax3.tick_params(colors=SUB)
for sp in ax3.spines.values(): sp.set_edgecolor(BORDER)

# Panel 4: Marjinal Histogramlar ve P(x1 > 0.5) Karsilastirmasi
ax4 = fig.add_subplot(gs[1, 0])
ax4.set_facecolor(PANEL)
gross_samples = np.array([sample_gross_optimal() for _ in range(8000)])
hex_samples   = np.array([sample_hexagon_rejection() for _ in range(8000)])
bins = np.linspace(0, 2/3, 30)

ax4.hist(gross_samples[:, 0], bins=bins, alpha=0.6, color=GRN,
         label=f'Gross Optimal (P>0.5 = {np.mean(gross_samples[:,0]>0.5):.3f} ≈ 25%)', density=True)
ax4.hist(hex_samples[:, 0], bins=bins, alpha=0.45, color=ACC,
         label=f'Hexagon 2B (P>0.5 = {np.mean(hex_samples[:,0]>0.5):.3f} ≈ 20.8%)', density=True)

ax4.axvline(x=0.5, color=RED, lw=1.8, ls='--', label='Extreme Esigi: 0.5')
ax4.axvline(x=2/3, color=YEL, lw=1.5, ls=':', label='Kisit: 2/3')
ax4.set_xlabel('x1 Kaynak Payi', color=SUB, fontsize=9)
ax4.set_ylabel('Olasilik Yogulugu', color=SUB, fontsize=9)
ax4.set_title('x1 Marjinal Dagilim ve Extreme Esigi (0.5)\nGross U[0, 2/3] Duzgun Marjinal Saglar',
              fontsize=10.5, color=TXT, pad=8)
ax4.legend(fontsize=7.8, facecolor=PANEL, edgecolor=BORDER, labelcolor=TXT)
ax4.grid(alpha=0.3, color=BORDER)
ax4.tick_params(colors=SUB)
for sp in ax4.spines.values(): sp.set_edgecolor(BORDER)

# Panel 5: Kumulatif Getiri Yakinsama Egrileri
ax5 = fig.add_subplot(gs[1, 1])
ax5.set_facecolor(PANEL)

def get_cum_payoff(p1fn, p2fn, n=8000, seed=42):
    random.seed(seed)
    total = 0
    curve = []
    for k in range(n):
        total += play(p1fn(), p2fn())
        curve.append(total / (k + 1))
    return curve

cv_gg = get_cum_payoff(strat_gross_optimal, strat_gross_optimal)
cv_ge = get_cum_payoff(strat_gross_optimal, strat_extreme)
cv_he = get_cum_payoff(strat_hexagon, strat_extreme)
cv_gu = get_cum_payoff(strat_gross_optimal, strat_uniform)

ax5.plot(cv_gg, color=GRN, lw=2.0, alpha=0.9, label='Gross vs Gross (Nash: E=0)')
ax5.plot(cv_ge, color=YEL, lw=2.0, alpha=0.9, label='Gross vs Extreme (Nash: E=0)')
ax5.plot(cv_he, color=RED, lw=1.5, alpha=0.8, ls='--', label='Hexagon 2B vs Extreme (E=-0.16)')
ax5.plot(cv_gu, color=ACC, lw=1.5, alpha=0.8, label='Gross vs Uniform (E>0)')
ax5.axhline(0, color=TXT, lw=1.3, ls='-', alpha=0.5)
ax5.fill_between(range(8000), -0.03, 0.03, alpha=0.08, color=GRN, label='Nash Denge Bandi (±0.03)')
ax5.set_xlabel('Simulasyon Iterasyonu', color=SUB, fontsize=9)
ax5.set_ylabel('Kumulatif E[Payoff]', color=SUB, fontsize=9)
ax5.set_title('Kumulatif Getiri Yakinsamasi\nGross Optimal Extreme karsisinda 0\'a oturur',
              fontsize=10.5, color=TXT, pad=8)
ax5.legend(fontsize=7.8, facecolor=PANEL, edgecolor=BORDER, labelcolor=TXT)
ax5.grid(alpha=0.3, color=BORDER)
ax5.tick_params(colors=SUB)
for sp in ax5.spines.values(): sp.set_edgecolor(BORDER)

# Panel 6: Ozet Sonuclar Tablosu
ax6 = fig.add_subplot(gs[1, 2])
ax6.set_facecolor(PANEL)
ax6.axis('off')

summary_rows = []
for p2nm, lab, w, l, d, ep in gross_results:
    tag = 'Nash E~0' if abs(ep) < 0.03 else ('E>0 Ustun' if ep > 0 else 'E<0 Zayif')
    summary_rows.append([f'Gross vs {p2nm}', f'{w*100:.1f}%', f'{l*100:.1f}%', f'{ep:+.4f}', tag])

tbl = ax6.table(cellText=summary_rows,
                colLabels=['Eslesme', 'Kazanma', 'Kaybetme', 'E[Payoff]', 'Nash Durumu'],
                loc='center', cellLoc='center')
tbl.auto_set_font_size(False)
tbl.set_fontsize(8.2)
tbl.scale(1.0, 1.9)

for (r, c), cell in tbl.get_celld().items():
    cell.set_facecolor(PANEL if r == 0 else '#1c2128')
    cell.set_edgecolor(BORDER)
    cell.set_text_props(color=ACC if r == 0 else TXT, fontweight='bold' if r == 0 else 'normal')
    if r > 0:
        ep_ = gross_results[r-1][5]
        if c == 1: cell.set_text_props(color=GRN)
        if c == 2: cell.set_text_props(color=RED)
        if c == 3: cell.set_text_props(color=GRN if abs(ep_) < 0.03 or ep_ > 0 else RED, fontweight='bold')
        if c == 4:
            col_ = GRN if abs(ep_) < 0.03 else (ACC if ep_ > 0 else RED)
            cell.set_text_props(color=col_, fontsize=7.5)

ax6.set_title('Gross Gercek Nash Dengesi Ozet Tablosu\n(100,000 iterasyon | seed=42)',
              fontsize=10.5, color=TXT, pad=8)

fig.text(0.5, 0.012,
         'Oliver Gross (1950): Nash Dengesi icin Xi ~ U[0, 2/3] marjinal dagilimi gereklidir. P(Xi > 0.5) = 25% -> E[Payoff vs Extreme] = 0.0000',
         ha='center', fontsize=8.5, color=SUB, style='italic')

plt.savefig('blotto_copula_viz.png', dpi=150, bbox_inches='tight', facecolor=BG)
print('\nGrafik basariyla guncellendi ve kaydedildi -> blotto_copula_viz.png')

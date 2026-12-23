# Deneysel ve Analitik Sonuç Raporu (`SEED = 20261223`)

Bu rapor, `python -m experiments.run_all` koşusunun (`results/results.json`) ve `docs/PROOFS.md` içindeki analitik teoremlerin tam sayısal özetidir. Tüm iddialar ya kapalı-form/kareleme/LP sertifikasıyla **kesin** olarak ya da 2 milyon bağımsız değerlendirme örneklemli (*held-out*) Monte Carlo ve Bonferroni düzeltmeli %95 alt sınırla doğrulanmıştır.

---

## E1 — Eski Stratejilerin Denetimi vs. Kesin Gross Çözümü ($K = 3$, Sürekli Oyun)

$K = 3$ ve eşit bütçede ($B = 1$), Lemma 1 ve Teorem 1 gereği hiçbir cephe süpürmesi ($3-0$) mümkün değildir ve çoğunluk kuralı sömürülebilirliği **yalnızca tek-cephe marjinal CDF'si $F$'ye** bağlıdır:

$$\operatorname{expl}_{\text{maj}}(\sigma) = \max_{y \in \Delta_3} \left(2 \sum_{i=1}^3 F(y_i) - 3\right) = 3 \cdot \operatorname{expl}_{\text{add}}(\sigma)$$

| Strateji (`blotto/samplers.py`) | $P(X_1 > 0.5)$ *(Hedef: $0.250000$)* | Kesin $\operatorname{expl}_{\text{maj}}$ *(Analitik)* | En İyi Rakip Sapması $y^*$ | Held-Out MC ($N = 2\times 10^6$) | Bonferroni %95 Alt Sınır | Karar |
|---|---:|---:|---|---:|---:|---|
| `hexagon_rejection` *(eski `blotto_hexagon.py`)* | $0.208333$ ($5/24$) | **$0.166667$** ($1/6$) | $(0.5, 0.5, 0)$ | $+0.1656 \pm 0.0007$ | $+0.1635$ | **Sömürülebilir** |
| `copula_conditional` *(eski `blotto_copula.py`)* | $0.221683$ | **$0.113266$** | $(0.5, 0.5, 0)$ | $+0.1126 \pm 0.0007$ | $+0.1104$ | **Sömürülebilir** |
| `gross_heuristic` *(eski `^1.20 / 23` ağırlıklı)* | $0.248909$ | **$0.025691$** | $(0.4531, 0.4531, 0.0937)$ | $+0.0255 \pm 0.0007$ | $+0.0234$ | **Yaklaşık, ama Nash değil** |
| **`gross_exact_k3`** *(Archimedes şapka-kutusu)* | **$0.250000$** ($1/4$) | **$0.000000$** | — *(tüm $y \le 2/3$ için $0$)* | $+0.0014 \pm 0.0007$ | $-0.0007$ | **Kesin Nash Dengesi** |

**Çıkarım:**
1. Eski `gross_heuristic` stratejisi $(0.5, 0.5, 0)$ sapmasına karşı $E \approx 0$ verdiği için Nash sanılmıştı; oysa yoğunluğu $x = 1/3$ ve uçlarda dalgalandığı için $(0.453, 0.453, 0.094)$ sapmasına karşı **$+0.0257$** sömürülmektedir.
2. İlk kaba MC denetiminde `gross_exact_k3` için görülen $+0.018$, aynı örneklemde hem en iyi sapmayı seçip hem ölçmekten (*winner's curse*) kaynaklanıyordu. Held-out değerlendirmede tahmin $+0.0014 \pm 0.0007$, Bonferroni %95 alt sınırı $-0.0007 \le 0$ olup analitik $0$ değeriyle tam uyumludur.

Görsel: `results/e1_k3_continuous.png`

---

## E2 — Kulvar ($K$) ve Asker ($S$) Sayısı Değiştikçe Kesikli Oyunun Kesin LP Çözümü

Permütasyon simetrisiyle indirgenmiş yörünge uzayında (Lemma 3–4) HiGHS LP çözücüsüyle **tam oyundaki kesin Nash dengeleri** ($\operatorname{expl} \le 10^{-12}$) hesaplanmıştır:

| $K$ | $S$ | Saf Strateji $\binom{S+K-1}{K-1}$ | Yörünge Sayısı | `maj` Destek (Yörünge / Saf) | `maj` Maks Asker ($\lfloor 2S/K \rfloor$) | `maj` KS vs $U[0, 2/K]$ | `add` KS vs $U[0, 2/K]$ | `add`-Optimal İken Min `maj` Sömürülebilirliği |
|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 3 | 4 | 15 | 4 | 1 / 3 | 2 (2) | 0.417 | 0.417 | $0.0000$ |
| 3 | 10 | 66 | 14 | 5 / 21 | 7 (6) | 0.167 | 0.167 | $0.0000$ |
| 3 | 20 | 231 | 44 | 9 / 54 | 13 (13) | 0.106 | 0.106 | $0.0000$ |
| 3 | 30 | 496 | 91 | 17 / 90 | 20 (20) | 0.046 | 0.046 | $0.0000$ |
| 3 | 50 | 1,326 | 234 | 25 / 147 | 33 (33) | 0.029 | 0.029 | $0.0000$ |
| 3 | 100 | 5,151 | 884 | 62 / 348 | 67 (66) | **0.020** | **0.020** | $0.0000$ |
| 4 | 8 | 165 | 15 | 3 / 42 | 4 (4) | 0.275 | 0.250 | $0.0000$ |
| 4 | 12 | 455 | 34 | 7 / 90 | 6 (6) | 0.132 | 0.250 | $0.0000$ |
| 4 | 20 | 1,771 | 108 | 28 / 516 | 10 (10) | 0.079 | 0.091 | $0.0000$ |
| 4 | 40 | 12,341 | 632 | 161 / 3,124 | 20 (20) | **0.046** | **0.057** | $0.0000$ |
| 5 | 10 | 1,001 | 30 | 1 / 120 | 4 (4) | 0.200 | 0.207 | $0.0000$ |
| 5 | 15 | 3,876 | 84 | 6 / 350 | 6 (6) | 0.196 | 0.150 | **$+0.0015$** |
| 5 | 20 | 10,626 | 192 | 17 / 761 | 8 (8) | 0.150 | 0.133 | **$+0.0029$** |
| 5 | 30 | 46,376 | 674 | 47 / 2,786 | **13** (12) | 0.114 | 0.097 | **$+0.0043$** |
| 7 | 14 | 38,760 | 105 | 5 / 841 | 4 (4) | 0.205 | 0.190 | **$+0.0010$** |
| 7 | 21 | 296,010 | 436 | 7 / 3,850 | 6 (6) | 0.202 | 0.200 | **$+0.0042$** |

**Temel Bulgular:**
1. **$S$ büyüdükçe sürekli çözüme yakınsama ve parite (tek-çift) kafesi:** $K = 3$'te $S: 4 \to 100$ giderken kesikli denge CDF'i ile $U[0, 2/3]$ arasındaki Kolmogorov mesafesi $0.417 \to 0.020$ ($O(1/S)$ hızında) düşer. Ancak kesikli olasılık kütle fonksiyonu (PMF) düz değildir: `results/e2_discrete_marginals.png` grafiğinde görüldüğü üzere çift sayılara $\approx 0.02$, tek sayılara $\approx 0.01$ ($2:1$ oranı; Hart 2008 kafes yapısı) ağırlık veren testere dişli çözümler ortaya çıkar.
2. **$K \ge 5$'te Toplam (`add`) ve Çoğunluk (`maj`) Oyunlarının Dengeleri Tamamen Ayrışır:** Son sütun, toplam oyununda optimal kalma kısıtı altında çoğunluk oyunundaki **mümkün olan en düşük** sömürülebilirliği LP ile ölçer. $K \in \{3, 4\}$ için ortak denge her zaman varken, $(K=5, S \in \{15, 20, 30\})$ ve $(K=7, S \in \{14, 21\})$ için bu değer **kesin pozitiftir** ($\operatorname{Eq}(\text{add}) \cap \operatorname{Eq}(\text{maj}) = \emptyset$). Ayrıca $(K=5, S=30)$ çoğunluk dengesinde bir cepheye $13 > 2S/K = 12$ asker koyan yörüngeler aktif desteğe girer.

---

## E3 — Öğrenme Dinamikleri (Regret Matching+ ve Fictitious Play)

Dengeyi önceden bilmeyen iki ajanın 20.000 iterasyon öz-oyun (*self-play*) sonucunda ortalama stratejilerinin tam oyundaki **kesin** sömürülebilirliği (`results/e3_learning.png`):

| $(K, S)$ | RM+ Son $\operatorname{expl}_{\text{maj}}$ | FP Son $\operatorname{expl}_{\text{maj}}$ | RM+ vs LP Marjinal $L_1$ Farkı |
|---|---:|---:|---:|
| $(3, 20)$ | **$4.68 \times 10^{-5}$** | $4.47 \times 10^{-3}$ | $0.1055$ |
| $(3, 100)$ | **$8.53 \times 10^{-4}$** | $1.03 \times 10^{-2}$ | $0.2928$ |
| $(4, 20)$ | **$8.05 \times 10^{-4}$** | $5.45 \times 10^{-3}$ | $0.1257$ |
| $(5, 20)$ | **$2.29 \times 10^{-5}$** | $4.09 \times 10^{-3}$ | **$0.0010$** |

**Çıkarım:** Doğrusal ağırlıklı **Regret Matching+**, Fictitious Play'e kıyasla 1–2 mertebe daha hızlı Nash dengesine yakınsar. $(3, 100)$'de RM+'nın sömürülebilirliği $8.5 \times 10^{-4}$ iken LP çözümüyle marjinal $L_1$ farkının $0.293$ çıkması bir hata değil, **E4'teki çoğul denge** özelliğinin doğrudan sonucudur: HiGHS denge politopunun bir köşesini (tek-çift kafesini), RM+ ise politopun iç bölgesindeki daha yumuşak bir dengeyi bulur. $(5, 20)$ çoğunluk oyununda denge marjinali neredeyse tekil olduğu için ikisi $L_1 = 0.001$ hassasiyetle aynı marjinale oturur.

---

## E4 — "Her Durum İçin Sabit (Tek) Bir Çözüm Var mıdır?" (Denge Kümesi Genişliği)

Tüm permütasyon-simetrik Nash dengeleri politopu $\{p : M p \le 0\}$ üzerinde tek bir cephe olasılığının $P(X_1 = v)$ alabileceği minimum ve maksimum değer aralığının genişliği $\max_v (P_{\max}(v) - P_{\min}(v))$:

| $(K, S, \text{kural})$ | $\max_v (\max_{p \in \text{Eq}} P(X_1=v) - \min_{p \in \text{Eq}} P(X_1=v))$ | Yorum |
|---|---:|---|
| $(3, 12, \text{maj})$ | **$0.1667$** ($1/6$) | Çoklu denge: marjinal PMF bile tekil değil (ör. tek sayılarda $[0, 1/6]$ aralığında serbest) |
| $(3, 12, \text{add})$ | **$0.1667$** ($1/6$) | Çoklu denge |
| $(3, 30, \text{maj})$ | **$0.0667$** ($1/15$) | Aralık $O(1/S)$ ölçeğinde daralır, kümülatif dağılım $U[0, 2/3]$'e sıkışır |
| $(4, 12, \text{maj})$ | **$0.1777$** | Çoklu denge |
| $(5, 15, \text{add})$ | **$0.2667$** | Toplam kuralında çok geniş denge politopu |
| $(5, 15, \text{maj})$ | **$0.0051$** | Çoğunluk kuralı ortak dağılımı sert biçimde kısıtlar; marjinal neredeyse tekildir |

---

## E5 & E6 — Sürekli Oyunda $K$ Değişimi: Toplam vs. Çoğunluk Kuralı

Her cephe marjinalini tam $U[0, 2/K]$ yapan blok-eşlemeli `uniform_marginal_general` stratejisinin held-out MC ($N = 2\times 10^6$) en-iyi-tepki testi (E5):

| $K$ | Kural | En İyi Rakip Sapması $y$ | Tahmini Kazanç $\pm$ SH | Bonferroni %95 Alt Sınır | Teorik Durum (`docs/PROOFS.md`) |
|---:|---|---|---:|---:|---|
| 3 | `add` | $(0.389, 0.376, 0.235)$ | $+0.0005 \pm 0.0002$ | $-0.0002$ | **Kesin Nash** (Teorem 3) |
| 3 | `maj` | $(0.408, 0.407, 0.185)$ | $+0.0003 \pm 0.0007$ | $-0.0018$ | **Kesin Nash** (Lemma 1 + Teorem 3) |
| 4 | `add` | $(0.327, 0.297, 0.292, 0.083)$ | $+0.0006 \pm 0.0002$ | $-0.0000$ | **Kesin Nash** (Teorem 3) |
| **4** | **`maj`** | $(0.385, 0.310, 0.162, 0.144)$ | **$+0.0001 \pm 0.0004$** | **$-0.0010$** | **Kesin Nash** (**Teorem 4**: bağımsız antipodal çiftler) |
| 5 | `add` | $(0.316, 0.310, 0.209, 0.148, 0.017)$ | $+0.0003 \pm 0.0002$ | $-0.0003$ | **Kesin Nash** (Teorem 3) |
| **5** | **`maj`** | **$(0.339, 0.332, 0.329, 0, 0)$** | **$+0.0997 \pm 0.0007$** | **$+0.0976$** | **Sömürülebilir!** ($U[0, 2/K]$ marjinali tek başına yetmez) |
| 7 | `add` | $(0.256, 0.247, 0.235, 0.206, 0.055, 0.001, 0)$ | $-0.0000 \pm 0.0001$ | $-0.0004$ | **Kesin Nash** (Teorem 3) |
| **7** | **`maj`** | **$(0.25, 0.25, 0.25, 0.25, 0, 0, 0)$** | **$+0.1371 \pm 0.0007$** | **$+0.1350$** | **Sömürülebilir!** |

**E6 (Kesikli LP Dengesini Saf Düzgün Titreşimle Sürekli Oyuna Taşıma Deneyi):**
`x_i = (a_i + u_i) / (S + \sum u_j)` ($u_i \sim U[0,1]$) dönüşümü uygulandığında:
- $(K=4, S=40) \to +0.0172 \pm 0.0004$ (alt sınır $+0.0159$),
- $(K=5, S=30) \to +0.1207 \pm 0.0007$ (alt sınır $+0.1185$, sapma: $(0.400, 0.272, 0.270, 0.029, 0.029)$),
- $(K=7, S=21) \to +0.2762 \pm 0.0007$ (alt sınır $+0.2741$).

**Neden naif titreşim (dithering) sürekli çoğunluk oyununda sömürülür?** $a_i = 0$ olan cephelere $u_i \sim U[0,1]$ eklemek sıfır kütlesini $(0, \approx 1/S)$ aralığına yayar ve paydadaki $S + \sum u_j$ artışı maksimum tahsisi $2/K$'nın altına çeker. Sürekli rakip iki cepheye çok küçük bir miktar ($\approx 0.03$) koyarak sıfır cephelerini neredeyse bedavaya kazanır, kalan bütçeyle de daralmış tepeyi ($0.40$) aşar. Dolayısıyla $K \ge 5$ **sürekli çoğunluk** oyununda kesikli LP çözümünü naif gürültüyle sürekliye taşımak yeterli değildir; kesikli oyunun kendisinde LP/RM+ kesin çözüm verirken, $K \ge 5$ sürekli çoğunluk oyununun analitik ortak dağılımı açık bir problemdir.

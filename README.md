# Colonel Blotto Oyununda Nash Dengesi, Algoritmaların Başarı Analizi ve $(K, S)$ Değiştikçe Stratejik Faz Geçişleri

[![Build LaTeX PDF Report](https://github.com/alperenbalim/Colonel-Blotto-Game/actions/workflows/build-pdf.yml/badge.svg)](https://github.com/alperenbalim/Colonel-Blotto-Game/actions/workflows/build-pdf.yml)

> **📄 Rapor Formatları:**
> - **PDF Raporu (Otomatik Derlenen):** [`blotto_rapor.pdf`](blotto_rapor.pdf) *(GitHub Actions her güncellemede `blotto_rapor.tex` dosyasından otomatik oluşturur)*
> - **LaTeX Kaynağı:** [`blotto_rapor.tex`](blotto_rapor.tex)
> - **Tam Matematiksel Kanıtlar:** [`docs/PROOFS.md`](docs/PROOFS.md)
> - **Ham Sayısal Sonuçlar:** [`results/RESULTS.md`](results/RESULTS.md) · [`results/results.json`](results/results.json)

---

## 1. Giriş: Oyun Kuralları ve "Yanlış Nash Testi" Tuzağı

İki komutan ellerindeki eşit kaynağı $K$ adet kulvara (cepheye) aynı anda ve birbirinden habersiz dağıtır:
- **Sürekli (Continuous) Blotto:** Bütçe sonsuz bölünebilir ($B = 1$, $\sum_{i=1}^K x_i = 1$, $x_i \ge 0$).
- **Kesikli (Discrete) Blotto:** Her oyuncunun $S$ adet tam sayılı askeri vardır ($\sum_{i=1}^K a_i = S$, $a_i \in \mathbb{Z}_{\ge 0}$).

Her cephede fazla asker koyan $1$ puan, eşitlikte her iki taraf $0.5$ puan alır. Net cephe farkı $d = s_1 - s_2 = \sum_{i=1}^K \operatorname{sign}(y_i - x_i)$ olmak üzere iki ayrı oyun kuralı vardır:
1. **Çoğunluk Kuralı (`maj`):** Maçı kazanan $+1$, kaybeden $-1$, beraberlik $0$ alır ($u_{\text{maj}} = \operatorname{sign}(d)$).
2. **Toplam Kuralı (`add`):** Kazanılan net cephe farkıyla orantılıdır ($u_{\text{add}} = d / K \in [-1, 1]$).

### Neden "Kendine Karşı $E \approx 0$" Testi Yanıltıcıdır?
Simetrik sıfır-toplamlı bir oyunda **her** strateji (örneğin Taş-Kağıt-Makas'ta hep Taş oynamak gibi çok kötü bir strateji bile) kendine karşı oynadığında simetriden ötürü tam $0$ verir. Gerçek Nash dengesi ölçütü **Sömürülebilirliktir (Exploitability)**:

$$\operatorname{expl}(\sigma) = \sup_{y} \mathbb{E}_{X \sim \sigma}[u(y, X)] \le 0$$

Yani rakip tüm uzaydaki **en iyi tepkiyi (best response)** oynadığında bile pozitif kazanç sağlayamıyorsa strateji gerçek bir Nash dengesidir.

---

## 2. Projede Kullanılan 10 Algoritmanın Başarı Karnesi

| Algoritma | Oyun Uzayı | Kural | Son Ölçülen Sömürülebilirlik ($\operatorname{expl}$, Hedef $= 0$) | Durum |
|---|---|---|---|---|
| `hexagon_rejection` *(eski)* | Sürekli, $K=3$ | `maj` / `add` | Kesin: $+0.1667$ (MC: $+0.1656$) | Başarısız (Sömürülür) |
| `copula_conditional` *(eski)* | Sürekli, $K=3$ | `maj` / `add` | Kesin: $+0.1133$ (MC: $+0.1126$) | Başarısız (Sömürülür) |
| `gross_heuristic` *(eski `^1.20/23`)* | Sürekli, $K=3$ | `maj` / `add` | Kesin: $+0.0257$ (MC: $+0.0255$) | Yaklaşık (Nash değil) |
| **`gross_exact_k3`** *(Archimedes küre)* | Sürekli, $K=3$ | `maj` ve `add` | **Kesin: $0.0000$** (MC: $+0.0014 \pm .0007$) | **Kesin Nash Dengesi** |
| **`uniform_marginal_general`** | Sürekli, her $K$ | `add` (tüm $K$) | **Kesin: $0.0000$** (MC alt sınır $\le 0$) | **Kesin Nash Dengesi** |
| **`uniform_marginal_general`** | Sürekli, $K=4$ | `maj` | **Kesin: $0.0000$** (MC: $+0.0001 \pm .0004$) | **Kesin Nash (Teorem 4)** |
| `uniform_marginal_general` | Sürekli, $K \ge 5$ | `maj` | $K=5$: $+0.0997$, $K=7$: $+0.1371$ | Çoğunlukta Çöker |
| **Yörünge-İndirgenmiş LP (HiGHS)** | Kesikli, her $(K,S)$ | `maj` ve `add` | **$\le 6.8 \times 10^{-13}$** (21 oyun) | **Kesin Nash Dengesi** |
| **Regret Matching+ (RM+)** | Kesikli, öz-oyun | `maj` | **$2.3 \times 10^{-5} - 8.5 \times 10^{-4}$** (20k adım) | **Çok Hızlı Yakınsama** |
| Fictitious Play (FP) | Kesikli, öz-oyun | `maj` | $4.1 \times 10^{-3} - 1.0 \times 10^{-2}$ (20k adım) | Yavaş Yakınsama |
| `lp_dithered_sampler` | Kesikli $\to$ Sürekli | `maj` ($K \ge 4$) | $K=4$: $+0.017$, $K=5$: $+0.121$, $K=7$: $+0.276$ | Naif Titreşim Sömürülür |

---

## 3. Deneysel Sonuçlar ve Grafikler (E1–E6)

### E1 — $K=3$ Sürekli Oyun: Eski Stratejiler vs. Kesin Gross (Archimedes Küre İzdüşümü)

![E1: K=3 Sürekli Oyun Marjinal Yoğunlukları ve Sömürülebilirlik](results/e1_k3_continuous.png)

- **Sol Panel:** Nash dengesi için tek kulvar marjinal yoğunluğunun $[0, 2/3]$ boyunca yüksekliği $1.5$ olan **tam düz kırmızı çizgi** (`gross_exact_k3`) olması şarttır. Mavi (`hexagon_rejection`) ve turuncu (`copula_conditional`) eğriler $x=1/3$'te çadır gibi yığıldığı için $x=0.5$ kesikli çizgisinin sağında kalan alanları $\%25$'in altına düşer ve $(0.5, 0.5, 0)$ hamlesine karşı sırasıyla **$+1/6 \approx +0.1667$** ve **$+0.1133$** kaybeder. Yeşil (`gross_heuristic`) ise dalgalı W profili yüzünden $(0.453, 0.453, 0.094)$ sapmasına karşı **$+0.0257$** açık verir.
- **Sağ Panel:** Analitik kesin sömürülebilirlik değerleri. `gross_exact_k3` sütunu tam $0$'dır (2 milyon bağımsız örneklemli Held-Out MC testinde Bonferroni $\%95$ alt sınırı $-0.0007 \le 0$).

---

### E2 — Kesikli $(K, S)$ Oyunlarda Kesin LP Çözümü: Parite Kafesi ve Tavan Delinmesi

![E2: Kesikli LP Dengesi Tek Cephe Marjinal Dağılımları](results/e2_discrete_marginals.png)

- **Testere Dişi Parite Yapısı:** $K=3, S=100$'de LP dengesi düz bir çubuk grafiği yerine çift sayılara $\approx 0.02$, tek sayılara $\approx 0.01$ ($2:1$ oranı; Hart 2008 kafesi) ağırlık verir; buna rağmen kümülatif dağılım $O(1/S)$ hızıyla $U[0, 2/3]$'e yakınsar ($\text{KS} = 0.020$).
- **Tavan Delinmesi ($K=5, S=30$):** Toplam kuralında (`add`, turuncu) maksimum asker tam $2S/K = 12$ iken, çoğunluk kuralında (`maj`, mavi) $v = 13$ noktasında pozitif olasılık oluşur.
- **Denge Kümelerinin Tam Ayrışması:** $K \in \{3, 4\}$ için ortak `add`+`maj` dengesi her zaman varken, $K=5$ ($S \in \{15,20,30\}$) ve $K=7$ ($S \in \{14,21\}$) için LP kesin olarak $\operatorname{Eq}(\text{add}) \cap \operatorname{Eq}(\text{maj}) = \emptyset$ olduğunu kanıtlamıştır.

---

### E3 — Öz-Oyun Öğrenme Dinamikleri: Regret Matching+ vs. Fictitious Play

![E3: Öğrenme Dinamikleri Yakınsaması](results/e3_learning.png)

- Log-log ölçekte düz çizgiler (**Regret Matching+**) 20.000 iterasyonda sömürülebilirliği $2.3 \times 10^{-5} - 8.5 \times 10^{-4}$ aralığına indirirken, kesikli çizgiler (**Fictitious Play**) $4.1 \times 10^{-3} - 1.0 \times 10^{-2}$ bandında kalır. RM+, FP'ye göre **10–180 kat daha keskin** yakınsama sağlar.

---

### E4, E5 & E6 — Çözüm Tekil mi? $K$ Büyüdükçe Faz Geçişi

![E4, E5 ve E6: Tekillik Aralığı ve K Faz Geçişi](results/e4_e5_uniqueness_and_phase.png)

- **Sol Panel (E4 — Tekillik):** $(K=3, S=12)$'de mavi çubuklar $0.1667$ genişliğindedir; yani tek bir sabit çözüm yerine **geniş bir denge politopu** vardır (LP köşedeki testere dişli dengeyi, RM+ iç bölgedeki pürüzsüz dengeyi bulur). $(K=5, S=15, \text{maj})$ kırmızı noktaları ise maksimum $0.0051$ genişlikle neredeyse tek bir marjinale sıkışır.
- **Sağ Panel (E5 & E6 — Faz Geçişi):**
  - Yeşil çubuklar (`add`): Tüm $K \in \{3,4,5,7\}$ için $\approx 0$ (Teorem 3).
  - Turuncu çubuklar (`maj`): $K=3$ ve **$K=4$'te tam $0$** (**Teorem 4:** bağımsız iki antipodal çiftin çoğunluk oyununda kesin Nash dengesi olduğu kanıtlandı), ancak **$K=5$'te $+0.100$**, **$K=7$'de $+0.137$**'ye fırlar!
  - Mor çubuklar (E6): Kesikli LP çözümüne naif $U[0,1]$ gürültü eklemek sıfır kulvarlarını şişirip tavanı daralttığı için sömürülebilir kalır ($K=5$: $+0.121$, $K=7$: $+0.276$).

---

## 4. Nash Dengesinin 6 Davranış Yasası

1. **Sabit (Saf) Çözüm Yoktur:** Optimal strateji daima bir olasılık dağılımıdır (karma strateji).
2. **İki Kat Tavanı ($2B/K$):** Sürekli toplam oyununda ve $K \in \{3,4\}$ çoğunluk oyununda hiçbir kulvara ortalamanın 2 katından fazla konulmaz; $[0, 2B/K]$ eşit sıklıkla taranır.
3. **Negatif Korelasyon (Copula):** Kulvarlar bağımsız değil, toplam bütçeyi koruyan tahterevalli/küre izdüşümü bağımlılığıyla seçilmelidir.
4. **Parite Kafesi ve Çoklu Denge:** Tam sayılı oyunda denge tek bir nokta değil konveks bir politoptur; $S \to \infty$ iken $O(1/S)$ hızıyla sürekli çözüme yaklaşır.
5. **$K \ge 5$ Çoğunluk Faz Geçişi:** 5 ve üzeri kulvarda `add` ve `maj` dengeleri kopar; tek-kulvar marjinali $U[0, 2/K]$ artık çoğunluk oyununda yetmez.
6. **Öz-Oyunla Öğrenilebilirlik:** Analitik formülü olmayan karmaşık kesikli oyunlarda RM+ öz-oyunu Nash dengesini otomatik bulur.

---

## 5. Gelecek Çalışmalar (Geliştirme Yol Haritası)

- **Büyük $(K, S)$ İçin Double Oracle + $O(K S^2)$ Dinamik Programlama Kahini:** Tüm yörüngeleri belleğe açmadan en iyi tepkiyi sırt çantası (knapsack) DP ile milisaniyelerde bularak $K=20, S=500$ ölçeğini çözmek.
- **$K \ge 5$ Sürekli Çoğunluk Oyunu İçin Sıfır-Koruyucu (Atomlu) Üreteçler & Sürekli PSRO:** E6'daki sıfır-şişmesi sorununu aşan atomlu pertürbasyonlar ve sinirsel üretici ağlar.
- **Asimetrik Bütçeler ($B_1 \neq B_2$) ve Ağırlıklı Kulvarlar ($w_i$):** Roberson (2006) rejim geçişleri ve farklı stratejik değere sahip cepheler.
- **Eksik Bilgili (Bayesian) ve Çok Oyunculu ($M \ge 3$) Blotto:** Counterfactual Regret Minimization (CFR+) ile çok aşamalı ve sisli kaynak tahsisi.

---

## 6. Proje Yapısı ve Çalıştırma

```powershell
# Birim testleri (29 test)
python -m pytest -q tests

# Hızlı doğrulama koşusu
python -m experiments.run_all --quick

# Tam deney seti (N = 2,000,000 held-out MC + 21 kesikli LP + RM+/FP)
python -m experiments.run_all
```

| Klasör / Dosya | Açıklama |
|---|---|
| [`blotto/samplers.py`](blotto/samplers.py) | Eski 3 yaklaşık sampler + kesin `gross_exact_k3` ve `uniform_marginal_general` |
| [`blotto/exact_k3.py`](blotto/exact_k3.py) | $K=3$ sürekli oyun için analitik/kareleme sömürülebilirlik hesabı |
| [`blotto/discrete.py`](blotto/discrete.py) | Simetri-indirgenmiş kesin LP (HiGHS), tekillik analizi, RM+ ve Fictitious Play |
| [`blotto/mc.py`](blotto/mc.py) | Held-Out Monte Carlo en-iyi-tepki motoru ve Bonferroni $\%95$ alt sınırı |
| [`docs/PROOFS.md`](docs/PROOFS.md) | Lemma 1–4, Teorem 1–4 kanıtları ve yöntemin geçerlilik sınırları |
| [`blotto_rapor.tex`](blotto_rapor.tex) | Derlenebilir tam Türkçe LaTeX raporu (GitHub Actions $\to$ `blotto_rapor.pdf`) |
| [`.github/workflows/build-pdf.yml`](.github/workflows/build-pdf.yml) | LaTeX'i otomatik PDF'e derleyen ve depoya/artifact'e yükleyen CI iş akışı |
| [`legacy/`](legacy/README.md) | İlk aşama scriptleri ve hata düzeltme tablosu |

# Colonel Blotto: Kanıtlı Çözücüler, Öğrenme Dinamikleri ve Sömürülebilirlik Analizi

Bu proje, simetrik sıfır-toplamlı **Colonel Blotto** oyununu hem **sürekli** (sonsuz bölünebilir kaynak, bütçe $B=1$) hem de **kesikli** ($S$ adet tam sayılı asker, $K$ kulvar/cephe) formülasyonlarda, iki farklı kazanma kuralı altında inceler:

- **Çoğunluk kuralı (`maj`)**: Fazla cephe kazanan $+1$, az kazanan $-1$, eşitlikte $0$ alır ($u_{\text{maj}} = \operatorname{sign}(s_1 - s_2)$).
- **Toplam kuralı (`add`)**: Normalize net cephe farkı ($u_{\text{add}} = (s_1 - s_2)/K \in [-1, 1]$).

## Temel Prensip: Neden "Kendine Karşı $E \approx 0$" Testi Yanlıştır?

Simetrik sıfır-toplamlı bir oyunda **her** strateji (tamamen rastgele veya çok kötü bir strateji dahil) kendine karşı oynadığında simetriden ötürü tam $0$ beklenen getiri verir. Bir $\sigma$ stratejisinin **Nash dengesi** olmasının gerçek ve tek ölçütü **sömürülebilirliktir (exploitability)**:

$$\operatorname{expl}(\sigma) = \sup_{y} \mathbb{E}_{X \sim \sigma}[u(y, X)] \le 0$$

Yani rakip **tüm uzaydaki en iyi tepkiyi (best response)** oynadığında bile pozitif kazanç elde edememelidir.

## Proje Yapısı

- [`blotto/samplers.py`](blotto/samplers.py): Sürekli strateji üreteçleri — eski projedeki 3 yaklaşık sampler (`hexagon_rejection`, `copula_conditional`, `gross_heuristic`) + kanıtlı kesin marjinal-düzgün samplerlar (`gross_exact_k3`, `uniform_marginal_general`).
- [`blotto/exact_k3.py`](blotto/exact_k3.py): $K=3$ sürekli oyun için **Monte Carlo gerektirmeyen** analitik/kareleme tabanlı kesin sömürülebilirlik hesabı.
- [`blotto/discrete.py`](blotto/discrete.py): Kesikli $(K, S)$ Blotto için simetri-indirgenmiş (yörünge uzayında) **kesin Doğrusal Programlama (LP / HiGHS)** çözücüsü, denge kümesi tekillik analizi ve öz-oyun öğrenme algoritmaları (**Regret Matching+** ve **Fictitious Play**).
- [`blotto/mc.py`](blotto/mc.py): Sürekli oyunlarda *winner's curse* (maksimumun yukarı sapması) hatasını önleyen **held-out (ayrı eleme ve değerlendirme örneklemli)** Monte Carlo en-iyi-tepki araması ve Bonferroni düzeltmeli %95 alt sınır hesabı.
- [`docs/PROOFS.md`](docs/PROOFS.md): Kodda kullanılan tüm teorem ve lemmaların matematiksel kanıtları ve yöntemin geçerlilik sınırları (açık kalan $K \ge 5$ sürekli çoğunluk dengesi dahil).
- [`experiments/run_all.py`](experiments/run_all.py): E1–E6 deneylerini uçtan uca çalıştırıp `results/` altına JSON ve grafik çıktıları üreten betik.
- [`results/RESULTS.md`](results/RESULTS.md): Tüm deneylerin sayısal sonuçları ve sorulara doğrudan yanıtlar.
- [`blotto_rapor.tex`](blotto_rapor.tex): Tüm algoritmaların, kanıtların, grafik açıklamalarının, Nash dengesi davranış yasalarının ve gelecek geliştirme önerilerinin yer aldığı kapsamlı Türkçe LaTeX raporu (`results/*.png` görsellerini otomatik içerir).
- [`tests/test_blotto.py`](tests/test_blotto.py): Teoremlerin, indirgemelerin ve çözücülerin birim testleri (`pytest`).
- [`legacy/`](legacy/README.md): İlk aşamadaki `blotto_hexagon.py` ve `blotto_copula.py` dosyaları ve içlerindeki hatalı çıkarımların düzeltme tablosu.

## Çalıştırma

```powershell
# Birim testleri (29 test)
python -m pytest -q tests

# Hızlı doğrulama koşusu
python -m experiments.run_all --quick

# Tam deney seti (2 milyon değerlendirme örneklemi + tüm (K, S) LP ve öğrenme deneyleri)
python -m experiments.run_all
```

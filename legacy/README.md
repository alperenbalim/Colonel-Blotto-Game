# legacy/ — eski scriptler (DÜZELTİLMİŞ DEĞERLENDİRME)

Bu klasördeki dosyalar tarihsel kayıt olarak değiştirilmeden saklanıyor. İçlerindeki bazı iddialar
**yanlış**. Doğru analiz `blotto/`, `experiments/` ve `docs/PROOFS.md` içinde.

| Dosya / iddia | Durum | Kesin değer (bkz. `results/RESULTS.md`, E1) |
|---|---|---|
| `blotto_hexagon.py`: "Hexagon vs Hexagon E≈0 ⇒ Nash kanıtlandı" | **Yanlış çıkarım.** Simetrik oyunda *her* strateji kendine karşı 0 verir. Nash koşulu: hiçbir sapma kazandırmamalı. | Hexagon'un sömürülebilirliği tam **1/6** (sapma: (½, ½, 0)) |
| `blotto_hexagon.py`: footer "3 rakibe karşı da E ≥ 0" | **Yanlış.** Extreme rakibine karşı E = −1/6. | — |
| `blotto_copula.py`: koşullu copula | Marjinaller düzgün değil (P(X>½) = 0.2217 ≠ 0.25). | Sömürülebilirlik 0.1133 |
| `blotto_copula.py`: `sample_gross_optimal` için "Tam Nash Dengesi" | **Yanlış.** `**1.20` ve `/23` elle ayarlanmış sabitler, marjinal tam düzgün çıkmıyor. | Sömürülebilirlik 0.0257 |
| Her iki dosya: elle seçilmiş 3–5 rakiple test | **Yetersiz yöntem.** Nash için rakibin *en iyi tepkisi* aranmalı. | Bunun yerine analitik formül (K=3) ve kesin LP (kesikli oyun) kullanılıyor |

Kesin Gross çözümü: `blotto.samplers.gross_exact_k3` (Archimedes şapka-kutusu izdüşümü). Sömürülebilirliği tam olarak 0 (`docs/PROOFS.md`, Teorem 3).

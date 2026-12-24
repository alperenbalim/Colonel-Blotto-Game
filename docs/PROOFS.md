# Kanıtlar ve Yöntemin Geçerlilik Sınırları

Kodda kullanılan her matematiksel iddia burada ya kanıtlanıyor ya da açıkça **"kaynaktan alınmış, burada yeniden kanıtlanmadı"** ya da **"açık / bilinmiyor"** diye işaretleniyor. Her iddianın sayısal karşılığı `tests/test_blotto.py` içinde test ediliyor.

## 0. Tanımlar

- İki oyuncu var, K cephe. Sürekli oyunda bütçe 1 (her strateji simpleks Δ = {x ≥ 0, Σxᵢ = 1} üzerinde bir dağılım), kesikli oyunda bütçe S asker (tam sayı).
- Cephe kuralı: fazla asker koyan 1 puan alır, eşitlikte 0.5 / 0.5.
- d = s₁ − s₂ = Σᵢ sign(yᵢ − xᵢ).
  - **Çoğunluk kuralı:** u_maj = sign(d)
  - **Toplam kuralı:** u_add = d / K
- Her iki oyun simetrik ve sıfır toplamlıdır: u(y, x) = −u(x, y).
- **Sömürülebilirlik:** expl(σ) = sup_y E_{X∼σ} u(y, X), yani rakibin en iyi saf sapmasıyla elde ettiği kazanç. Karma sapma, saf sapmaların ortalamasıdır, dolayısıyla supremum saf sapmalarla alınabilir.
- **Gerçek (Önerme 0):** Simetrik sıfır toplamlı oyunda değer 0'dır ve (σ, σ) bir Nash dengesidir ⇔ expl(σ) ≤ 0.
  - *Kanıt:* u ters-simetrik olduğundan E u(σ, σ) = 0. Değer v için hem v ≤ 0 hem v ≥ 0 sağlanır; v > 0 olsaydı oyuncu 2 aynı stratejiyle −v'yi garantilerdi. (σ, σ) Nash ⇔ hiçbir sapma 0'ı aşmaz ⇔ expl ≤ 0. ∎

> [!IMPORTANT]
> Eski projedeki "Hexagon vs Hexagon E≈0 ⇒ Nash" testi **her** simetrik strateji için 0 verir, çünkü E u(σ, σ) = 0 her zaman doğrudur. Bu test bilgi taşımaz. Tek geçerli test expl(σ) ≤ 0 koşuludur.

## 1. K = 3, sürekli oyun

**Lemma 1 (süpürme yok).** Σyᵢ = Σxᵢ = 1 ve hiçbir cephede eşitlik yoksa d ∈ {−1, +1}. Dolayısıyla u_maj = d ve u_add = d/3.

*Kanıt:* Üç cephenin hepsinde yᵢ > xᵢ olsaydı Σy > Σx olurdu, bu çelişkidir. Hepsinde yᵢ < xᵢ de aynı şekilde imkânsız. Eşitlik yoksa her terim ±1 ve toplam tek sayı, ±3 dışlandığı için d = ±1. ∎

**Sonuç:** K = 3'te çoğunluk ve toplam oyunları aynı oyundur (getiri sadece 3 katı). Dengeleri birebir aynıdır. Kesikli oyunda eşitlikler mümkün olduğu için bu denklik **kesin değildir**.

**Teorem 1 (getiri yalnızca marjinallere bağlı).** σ'nın marjinal CDF'leri Fᵢ olsun ve P(Xᵢ = yᵢ) = 0 olsun. O zaman:

E u_maj(y, X) = Σᵢ (2Fᵢ(yᵢ) − 1), ve dolayısıyla expl_maj(σ) = max_{y∈Δ} 2ΣFᵢ(yᵢ) − 3.

*Kanıt:* Lemma 1'e göre u_maj = Σ sign(yᵢ − Xᵢ) (h.h.). Beklentinin doğrusallığından E sign(yᵢ − Xᵢ) = P(Xᵢ < yᵢ) − P(Xᵢ > yᵢ) = 2Fᵢ(yᵢ) − 1. ∎

Bu teoremin önemi: K = 3'te sömürülebilirlik **Monte Carlo gerektirmeden** hesaplanabilir. Kod: `blotto/exact_k3.py`. Maksimizasyon 1/600 aralıklı ızgara artı Nelder–Mead ile yapılıyor. CDF'lerin kaynağı:
- Hexagon: kapalı form
- Copula: 1-boyutlu kareleme
- Heuristic: Gauss–Legendre kareleme

Her CDF, kendi sampler'ına karşı KS testiyle doğrulandı (`test_marginal_cdf_matches_sampler`). Formül ayrıca doğrudan simülasyonla karşılaştırıldı (`test_marginal_formula_vs_direct_simulation`).

**Hexagon için kapalı form.** Altıgende 2-boyutlu düzgün dağılımın marjinal yoğunluğu:
- f(t) = 3(⅓ + t), t ∈ [0, ⅓] aralığında
- f(t) = 3(1 − t), t ∈ [⅓, ⅔] aralığında

Buradan F(½) = 19/24 ve P(X > ½) = 5/24 çıkar. y = (½, ½, 0) sapması 2(19/24 + 19/24 + 0) − 3 = **1/6** kazandırır. Sayısal maksimizasyon da 0.166667 buluyor. F, [⅓, ⅔] aralığında içbükey olduğu için simetrik bölüşüm o bölgede en iyisidir.

**Teorem 2 (Archimedes şapka-kutusu → düzgün marjinal).** V, S² üzerinde düzgün dağılsın. e₁ = (1, −1, 0)/√2 ve e₂ = (1, 1, −2)/√6 olsun (x₁ + x₂ + x₃ = 0 düzleminin ortonormal tabanı). Bu durumda X = ⅓·𝟙 + (V₁e₁ + V₂e₂)/√6 için Xᵢ ∼ U[0, ⅔] ve ΣXᵢ = 1.

*Kanıt:*
- Xᵢ = ⅓ + ⟨V, aᵢ⟩/√6 yazılabilir, burada aᵢ = (e₁ᵢ, e₂ᵢ, 0) ve ‖aᵢ‖² = ⅔ (her i için).
- Archimedes teoremine göre birim küre üzerinde düzgün V için herhangi bir birim vektör b ile ⟨V, b⟩ ∼ U[−1, 1]. (Küre kuşağının alanı yalnızca yüksekliğe bağlıdır: 2πh.)
- Dolayısıyla Xᵢ = ⅓ + (√(⅔)/√6)·U = ⅓ + U/3, U ∼ U[−1, 1] ⇒ Xᵢ ∼ U[0, ⅔].
- Σe₁ᵢ = Σe₂ᵢ = 0 olduğundan ΣXᵢ = 1. ∎

Kod: `samplers.gross_exact_k3`. Geometrik yorum: altıgenin iç teğet çemberi üzerine oturan yarım kürenin düzleme izdüşümü. Bu, Gross–Wagner'in bilinen yapısıdır.

**Teorem 3 (denge, her K için toplam kuralı; K = 3'te çoğunluk kuralı da).** σ'nın her marjinali U[0, 2/K] ve ΣXᵢ = 1 olsun. O zaman her y ∈ Δ için E u_add(y, X) ≤ 0, yani σ toplam oyununun bir Nash dengesidir. K = 3'te Lemma 1 sayesinde çoğunluk oyununun da dengesidir.

*Kanıt:*
- u_add = (1/K)Σ sign(yᵢ − Xᵢ), K ne olursa olsun doğrusaldır.
- F(t) = min(1, Kt/2) ≤ Kt/2 olduğundan:
  E u_add = (1/K)Σ(2F(yᵢ) − 1) ≤ (1/K)(KΣyᵢ − K) = 0.
- Önerme 0 ile sonuç gelir. ∎

**Her K için yapı (`uniform_marginal_general`):**
- Çift K: cephe çiftleri (U, 2/K − U), U ∼ U[0, 2/K]. Her çiftin iki marjinali de düzgün, toplamı 2/K.
- Tek K: bir üçlü blok olarak gross_exact_k3 · 3/K (marjinaller U[0, 2/K], toplam 3/K), kalan cepheler çiftler.
- Toplam: K/2 · 2/K = 1 (çift K), 3/K + (K − 3)/K = 1 (tek K).
- Cephelerin rastgele permütasyonu marjinalleri korur.

Testler: `test_uniform_marginal_general` (K = 2…8) ve `test_gross_exact_uniform_marginals`.

> [!NOTE]
> **Gereklilik burada kanıtlanmadı.** "Toplam oyununda *her* dengenin marjinalleri U[0, 2/K]'dır" iddiası Gross & Wagner (1950, RAND RM-424) sonucudur. Burada sadece yeterlilik (Teorem 3) kanıtlandı.

## 2. K ≥ 4: çoğunluk kuralında ortak dağılım belirleyicidir (K = 4 kesin çözüm, K ≥ 5 ayrışma)

K ≥ 4'te cepheleri süpürmek mümkündür ve sign(d) doğrusal değildir. Getiri artık yalnızca tek-cephe marjinallerine değil, **ortak dağılıma (copula)** bağlıdır. Aynı U[0, 2/K] marjinallerine sahip iki strateji çoğunluk oyununda çok farklı sömürülebilirlik gösterebilir.

**Teorem 4 (K = 4 sürekli çoğunluk kuralı: bağımsız antipodal çiftler kesin Nash dengesidir).** U₁, U₂ ∼ U[0, ½] bağımsız olsun. (U₁, ½ − U₁, U₂, ½ − U₂) vektörünün (veya cepheleri rastgele permüte edilmiş hali olan `uniform_marginal_general(K=4)` stratejisinin) sürekli K = 4 **çoğunluk** oyununda sömürülebilirliği tam olarak 0'dır: her y ∈ Δ₄ için E u_maj(y, X) ≤ 0.

*Kanıt:* Sabit bir eşleme (ör. {1,2} ve {3,4}) koşullandırması altında y = (a, b, c, d) ∈ Δ₄ alalım. Simetriden a + b ≥ ½ olsun; δ = a + b − ½ ∈ [0, ½] tanımlayalım, dolayısıyla c + d = ½ − δ ≤ ½ olur.
1. **İkinci çift (c + d = ½ − δ):** c, d ≥ 0 ve c + d ≤ ½ olduğundan 0 ≤ c ≤ ½ − d ≤ ½ sağlanır.
   - y bu çiftte iki cepheyi birden kazanamaz (U₂ < c ve ½ − U₂ < d ⇒ ½ < c + d, çelişki).
   - y iki cepheyi birden kaybeder (D₂ = −2) ⇔ c < U₂ < ½ − d; bunun olasılığı tam olarak p₂ = ((½ − d) − c) / (½) = 2δ'dır. Aksi halde (ölçüsü 0 olan eşitlikler hariç) bir kazanır bir kaybeder (D₂ = 0).
2. **Birinci çift (a + b = ½ + δ):** Benzer şekilde y iki cepheyi birden kaybedemez (D₁ ∈ {0, +2}). İki cepheyi birden kazanma olayı U₁ ∈ (max(0, ½ − b), min(½, a)) aralığıdır; uzunluğu min(½, a) − max(0, ½ − b) ≤ a − (½ − b) = δ olduğundan p₁ = P(D₁ = +2) ≤ 2δ olur (a, b ≤ ½ ise eşitlik: p₁ = 2δ).
3. **Birleştirme:** U₁ ve U₂ bağımsız olduğundan toplam net cephe farkı D = D₁ + D₂ ∈ {−2, 0, +2} değerlerini alır:
   - P(D = +2) = P(D₁ = +2, D₂ = 0) = p₁(1 − 2δ)
   - P(D = −2) = P(D₁ = 0, D₂ = −2) = (1 − p₁)(2δ)
   Çapraz terim −2p₁δ sadeleşir ve E[sign(D)] = p₁(1 − 2δ) − (1 − p₁)(2δ) = p₁ − 2δ ≤ 0 elde edilir. Her permütasyon koşullandırmasında beklenti ≤ 0 olduğundan rastgele permütasyon ortalamasında da E u_maj(y, X) ≤ 0'dır. ∎

*(Doğrulama: E5'te K = 4 maj için 2 milyon bağımsız örneklemle en iyi sapma kazancı +0.0001 ± 0.0004, Bonferroni %95 alt sınırı −0.0010 çıkmıştır; Teorem 4 ayrıca `lean/Blotto/Continuous.lean` içinde `k4_symmetric_antipodal_uMaj_nonpos` olarak makine tarafından sıfır `sorry` ile kanıtlanmıştır. Kesikli K = 4 oyununda ise E2'deki çift bütçelerin S ∈ {8, 12, 20, 30, 40} tamamında iki eşit tam yarıya bölünebildiği için ortak add+maj dengesi mevcuttur; tek bütçelerde S ∈ {9, 11, 13, 15} iki tam yarıya bölünememe kaynaklı küçük bir O(1/S) parite farkı oluşur ve S → ∞ sürekli limitinde 0'a kapanır.)*

**K ≥ 5 için ayrışma:**
- Sürekli oyunda (E5, held-out MC + Lean 4 kapalı form): `uniform_marginal_general` K = 5'te y = (⅓, ⅓, ⅓, 0, 0) sapmasıyla analitik olarak **tam +1/10 = +0.1000** (`lean/Blotto/Continuous.lean`: `k5_block_antipodal_exact_exploitability`; 2M MC ölçümü: +0.0997 ± 0.0007), K = 7'de y = (¼, ¼, ¼, ¼, 0, 0, 0) sapmasıyla **+0.137** sömürülmektedir (Bonferroni %95 alt sınırları +0.0976 ve +0.1350). Neden? K = 5'te 3'lü blokta (bütçe 3/5) iki farklı cephenin aynı anda ≥ 1/3 olması imkânsızdır (1/3 + 1/3 = 2/3 > 3/5, ayrık olaylar) ve 2'li blokta (⅓ + ⅓ > ⅖) en az 1 cephe garanti kazanılır.
- Kesikli oyunda bile (E2, kesin LP): (K = 5, S ∈ {15, 20, 30}) ve (K = 7, S ∈ {14, 21}) için `min_maj_expl_given_add_optimal > 0` çıkmıştır; yani **toplam oyununun hiçbir Nash dengesi çoğunluk oyununun Nash dengesi değildir** (`Eq(add) ∩ Eq(maj) = ∅`).

> [!WARNING]
> Sürekli çoğunluk oyununun **K ≥ 5** için kapalı-form dengesini bu projede **türetmedik**. Doğrulayabildiğimiz genel bir kapalı form da bilmiyoruz; bu konu K ≥ 5 için **açık** bırakılıyor.
>
> Buradaki yaklaşım:
> 1. Kesikli oyunu her (K, S) için kesin LP ile çözmek (§3).
> 2. Bu çözümü sürekli oyuna titreşimle (dithering) taşıyıp, sömürülebilirliğe istatistiksel olarak geçerli bir **alt sınır** koymak (E6).
>
> Sürekli K ≥ 5 çoğunluk oyunu için analitik **üst sınır** (yani "bu sürekli strateji en fazla ε sömürülür" garantisi) elimizde yok.

## 3. Kesikli oyun: kesin çözüm

**Lemma 3 (permütasyona değişmez denge vardır).** G = S_K cephe permütasyonları olsun. U(σa, σb) = U(a, b) sağlanır. p optimalse σp de optimaldir. Optimal stratejiler kümesi konveks olduğu için p̄ = |G|⁻¹ Σσp de optimaldir ve G-değişmezdir. ∎

**Lemma 4 (yörünge indirgemesi kesin).** Yörüngeleri sıralı bölünümler temsil etsin. Değişmez bir p için pᵣ, r yörüngesinin toplam olasılığı olsun (yörünge içinde düzgün dağılmış). O zaman:
1. (Up)_a yalnızca a'nın yörüngesine bağlıdır. Dolayısıyla tam oyundaki maks sapma = max_c (Mp)_c, burada M[c, r] = ort_{b∈r} U(rep_c, b).
2. M ters-simetriktir.

*Kanıt:*
1. a = σ(rep_c) ise U(σ rep_c, b) = U(rep_c, σ⁻¹b), ve σ⁻¹, r yörüngesini kendine birebir eşler.
2. Aynı argümanla M[c, r] = ort_{a∈c, b∈r} U(a, b), ve U'nun ters-simetrisi M'ye geçer. ∎

**LP sertifikası:** min t öyle ki Mp ≤ t·𝟙, Σp = 1, p ≥ 0. Lemma 3 ve 4 ile t* = 0 olur ve çözüm p tam oyunda kesin dengedir.
- Sertifika kayan noktalı aritmetikte yeniden hesaplanıyor: max(Mp) ≤ ~1e-13 (getiriler O(1) ölçeğinde).
- `test_reduction_is_exact`, indirgemeyi küçük oyunlarda **tam ödeme matrisiyle** karşılaştırıyor.

> [!NOTE]
> Genel 21 oyunluk E2 taramasında HiGHS kayan noktalı aritmetik (~1e-13 tolerans) kullanır; bunun yanında `lean/Blotto/Discrete.lean` modülü seçilmiş oyunlar için ((3, 6), (3, 10) kesin Nash sertifikaları ve (5, 6) için 210 saf stratejinin tamamında `Eq(add) ∩ Eq(maj) = ∅` Farkas ikil kanıtı) **tam kesirli (`ℚ` / `ℤ`) ve sıfır yuvarlama hatalı** çekirdek sertifikalarını üretir.

**Denge kümesi ve tekillik (E4).** Denge kümesi {p : Mp ≤ 0} bir politoptur. Her v için P(X₁ = v) değerinin bu politop üzerindeki min ve maksını LP ile hesaplıyoruz. Aralık genişse **tek bir çözüm yoktur**; denge marjinalleri bile belirli değildir.

Not: Değişmez olmayan dengelerin cephe-ortalaması alınmış marjinalleri de bu aralıkta kalır (Lemma 3'teki ortalama).

**Önerme 5 (öz-oyun pişmanlığı = sömürülebilirlik).** İki oyuncu da aynı p_t dizisini oynasın. M ters-simetrik olduğu için p_tᵀMp_t = 0 ve oyuncunun dış pişmanlığı R_T = max_c Σ_t (Mp_t)_c = T · max_c (M p̄_T)_c. Dolayısıyla expl(p̄_T) = R_T / T.

Regret matching'in pişmanlığı O(√T) ile sınırlı olduğu için sömürülebilirlik O(1/√T) hızıyla 0'a gider. (RM+ ve doğrusal ağırlıklı ortalama için bkz. Tammelin vd. 2015.) E3'te ortalama stratejinin **kesin** sömürülebilirliği ölçülüyor; iddia sadece teoriye dayanmıyor.

## 4. Monte Carlo ne zaman, nasıl geçerli?

- **Winner's curse (maksimumun yukarı sapması):** N adayın en iyisini aynı örneklemle hem seçip hem ölçmek sömürülebilirliği abartır. İlk denetimde Gross-kesin için +0.018 çıkmasının sebebi buydu.
- Bu yüzden held-out yöntem kullanılıyor: adaylar örneklem A'da seçiliyor, örneklem B'de (2M bağımsız örnek) ölçülüyor, Bonferroni düzeltmeli %95 alt sınır raporlanıyor.
- MC yalnızca **alt sınır** verir. "Bu strateji Nash'tir" iddiası ancak analitik kanıtla (Teorem 1–3) veya kesin LP sertifikasıyla (§3) yapılabilir.
- Kalibrasyon kontrolü: Teorem 3'e göre sömürülebilirliği tam 0 olan stratejilerde MC'nin pozitif alt sınır **vermemesi** gerekir (E1 gross_exact satırı, E5 toplam kuralı satırları).

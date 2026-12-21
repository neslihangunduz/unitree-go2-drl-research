# Hafta 2 Raporu — Derin Pekiştirmeli Öğrenme Algoritmalarının Karşılaştırılması (PPO, SAC, TD3)

**Proje:** Unitree Go2 Dört Bacaklı Robotlarda Enerji Verimli Hız Takibi (Çalışma 1 — Hazırlık Aşaması)  
**Kapsam:** OpenAI Spinning Up çerçevesi, Sutton & Barto okuma bağlamı, algoritma mekanizmaları ve hiperparametre analizi

---

## 1. Giriş ve Temel Paradigma: On-Policy vs. Off-Policy

Dört bacaklı robotlarda hız takibi (`vx`, `vy`, `ωz`) ile enerji verimliliğini (özellikle ulaşım maliyeti, CoT) aynı anda optimize etmek, yüksek boyutlu ve sürekli eylem uzaylı bir kontrol problemidir. Bu aşamada seçilecek derin pekiştirmeli öğrenme (DRL) algoritması yalnızca nihai bölüm ödülünü değil; **örnek verimliliğini, duvar saati süresini, paralel simülasyon ölçeklenebilirliğini ve politika kararlılığını** belirler.

* **On-Policy Yaklaşım (PPO):** Güncel politikanın topladığı veriyi işler; eski politikaların ürettiği geçişleri *replay buffer* içinde biriktirmez. İstatistiksel olarak daha tutarlı bir politika gradyanı kestirimi sunar ve 2048–4096 paralel ortamda yüksek veri aktarım hızına (FPS) ulaşabilir. Buna karşılık örnek verimliliği off-policy yöntemlere göre daha düşüktür.
* **Off-Policy Yaklaşım (SAC, TD3):** Geçmiş etkileşimleri *replay buffer* içinde saklayarak farklı politikalarla üretilmiş veriyi defalarca yeniden kullanır. Örnek verimliliği yüksektir; ancak büyük paralel ortam sayılarında bellek (RAM/VRAM) tüketimi, senkronizasyon maliyeti ve erken aşama Q-kestirimi kararsızlığı öne çıkar.

Hafta 1'de `CartPole-v1` üzerinde kurduğumuz `terminated` / `truncated` ayrımı ve yeniden üretilebilirlik disiplini, Hafta 2'deki teorik karşılaştırmanın da temelidir: değer kestirimi hangi ailede kullanılırsa kullanılsın, ufuk sınırı (`truncated`) ile gerçek sonlanma (`terminated`) birbirine karıştırılmamalıdır.

---

## 2. Algoritmaların Mekanizmaları ve Kavramsal Farklar

### 2.1 PPO (Proximal Policy Optimization)
PPO, Trust Region Policy Optimization (TRPO) ailesinin ikinci derece optimizasyon ve karmaşık kısıt çözücü ihtiyacını ortadan kaldıran pratik karşılığıdır.

* **Avantaj Kestirimi (GAE):** Tek adımlı TD farklarının düşük varyans/yüksek yanlılık yapısıyla Monte Carlo getirilerinin yüksek varyans/düşük yanlılık yapısını $\lambda \in [0, 1]$ katsayısı üzerinden dengeler. Zaman sınırı dolduğunda (`truncated`) kritik ağın bootstrap değerini sıfırlamamak için yalnızca `terminated` maskesi kullanılır.
* **Kırpılmış Hedef Fonksiyonu:** Politika oranı $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{\text{old}}}(a_t|s_t)}$ değerini $[1-\epsilon, 1+\epsilon]$ bandına kırparak tek bir güncelleme adımında politikanın kontrolsüz biçimde uzaklaşmasını engeller.
* **Entropi Düzenlemesi:** Politika dağılımının erken aşamada tek bir eyleme çökmesini önlemek için toplam kayba entropi bonusu ekler; yüksek torklu kontrol görevlerinde keşif ile titreşim arasındaki dengeyi belirler.

### 2.2 SAC (Soft Actor-Critic)
SAC, standart beklenen getiri maksimizasyonunu **maksimum entropi RL** çerçevesiyle genişletir; amaç yalnızca yüksek ödül toplamak değil, aynı zamanda politikanın stokastisitesini koruyarak farklı çözüm yollarını açık tutmaktır.

* **Entropi Düzenlemesi ve Otomatik Sıcaklık ($\alpha$):** Hedef fonksiyona politika entropisi eklendiğinden keşif dışsal gürültüyle değil, doğrudan politikanın içine gömülür. Otomatik $\alpha$ ayarı, ödül ölçeği değiştiğinde keşif şiddetini uyarlamaya yardımcı olur.
* **İkili Eleştirmen (Twin Q) ve Hedef Ağlar:** Tek Q-ağıyla oluşan pozitif yanlılığı azaltmak için iki ayrı Q-ağı eğitilir ve hedef ağlar Polyak yumuşatması ($\tau$) ile yavaş güncellenir.
* **Sürekli Kontrol Davranışı:** Stokastik aktör yapısı sayesinde çok modlu yürüyüş stratejilerine yönelebilir; değerlendirme aşamasında ise deterministik ortalama/mod eylem kullanılabilir.

### 2.3 TD3 (Twin Delayed Deep Deterministic Policy Gradient)
TD3, DDPG'deki fonksiyon yaklaştırma hatalarını ve değer şişmesini gidermek için üç temel mühendislik düzeltmesi getirir.

* **Kırpılmış İkili Q-Öğrenme & Hedef Ağlar:** İki eleştirmenin ürettiği değerlerin minimumu hedef Q hesabına girer; böylece aktörün hatalı "tepe" noktaları sömürmesi baskılanır.
* **Gecikmeli Politika Güncellemesi:** Aktör ve hedef ağlar, eleştirmen ağından daha seyrek (örneğin her 2 güncellemede 1) güncellenir; Q-yüzeyi oturmadan politikanın savrulması engellenir.
* **Hedef Politika Gürültüsü:** Hedef eyleme eklenen kırpılmış gürültü, deterministik politikanın Q-fonksiyonundaki keskin sıçramalardan yararlanmasını zorlaştırır; dışsal keşif gürültüsü ise eğitim sırasında ayrıca verilir.

---

## 3. Hiperparametre Tablosu ve İşlevleri

| Algoritma | Hiperparametre | Ne İşe Yarar? | Paralel Simülasyon / Go2 Etkisi |
| :--- | :--- | :--- | :--- |
| **PPO** | `num_steps` / `n_steps` | Ortam başına toplanan rollout uzunluğunu belirler. | `num_envs` ile çarpılarak toplam batch boyutunu kurar. |
| **PPO** | `clip_range` ($\epsilon$) | Politika oranının kırpma bandını sınırlar. | Agresif güncellemeleri keser; kararlılığı korur. |
| **PPO** | `gae_lambda` ($\lambda$) | GAE'de yanlılık–varyans dengesini ayarlar. | `terminated` ile birlikte uzun ufuklu yürüyüşte kritik. |
| **PPO** | `ent_coef` | Entropi bonusunun toplam kayıptaki ağırlığı. | Yüksek değerler eklem titreşimini artırabilir. |
| **PPO** | `n_epochs` / `minibatch_size` | Aynı rollout verisi üzerinde yapılan geçiş sayısı ve alt-parti boyutu. | Fazla epoch politika kaymasına (KL artışı) yol açabilir. |
| **SAC** | `buffer_size` | Replay buffer'da tutulacak maksimum geçiş sayısı. | Çok sayıda paralel ortamda RAM/VRAM sınırını zorlar. |
| **SAC** | `tau` ($\tau$) | Hedef Q-ağlarının Polyak yumuşak güncelleme katsayısı. | Küçük değerler hedefi dengeler, yakınsamayı yavaşlatabilir. |
| **SAC** | `alpha` / `target_entropy` | Entropi sıcaklığı ve hedef entropi eşiği. | Ödül cezaları (CoT/tork) değiştiğinde keşfi dengeler. |
| **SAC** | `batch_size` / `learning_starts` | Güncelleme örneklemi ve ilk dolum eşiği. | Erken güncellemelerde Q-kestirimi kararsızlaşabilir. |
| **TD3** | `policy_delay` | Kaç eleştirmen adımında bir aktör/hedef güncellemesi yapılacağı. | Genellikle `2`; Q-kestiriminin oturmasını bekler. |
| **TD3** | `policy_noise` / `noise_clip` | Hedef eyleme eklenen gürültü ve kırpma sınırı. | Q-fonksiyonunu yumuşatarak aşırı güveni azaltır. |
| **TD3** | `exploration_noise` | Veri toplama sırasında eyleme eklenen keşif gürültüsü. | SAC'taki entropi mekanizmasının yerini alır. |
| **TD3** | `tau` / `buffer_size` | Hedef ağ yumuşatma katsayısı ve buffer kapasitesi. | SAC ile aynı bellek/örnek bütçesinde tutulmalıdır. |

---

## 4. Unitree Go2 Hız Takibi ve Enerji Verimliliği Perspektifi

| Karşılaştırma Boyutu | PPO | SAC | TD3 |
| :--- | :--- | :--- | :--- |
| **Örnek Verimliliği** | Düşük–Orta | Yüksek | Yüksek |
| **2048–4096 Ortam Ölçeklenmesi** | Çok yüksek (doğrudan GPU akışı) | Sınırlı (buffer/senkron yükü) | Sınırlı (buffer/senkron yükü) |
| **Keşif Yapısı** | Politika entropisi | Maksimum entropi + $\alpha$ | Dışsal gürültü |
| **Çıktı Politikası** | Stokastik | Stokastik (değerlendirmede ortalama/mod) | Deterministik |
| **Başlıca Risk** | Veri israfı, `lr`/`clip` hassasiyeti | Buffer bellek maliyeti, $\alpha$ ayarı | Kırılgan keşif, yerel minimum |

Deney Grubu B kapsamında algoritmalar tek bir ödül fonksiyonu (Grup A'nın en iyi varyantı) ve eşit duvar saati bütçesi altında kıyaslanmalıdır. Off-policy yöntemlerin yüksek ortam sayısında geride kalması bir "başarısızlık" değil, `256, 1024, 4096` ortam taramasıyla raporlanması gereken doğrudan bir ölçeklenme bulgusudur.

---

## 5. Sonuç ve Sonraki Adım Notu
Bu rapor, Hafta 2 kapsamındaki teorik ve hiperparametre çerçevesini kurar; henüz Isaac Lab/skrl koşularını içermediği için literatür ve mimari karşılaştırması niteliğindedir. Hiperparametre ayarında her algoritmaya eşit bütçe ayrılması, sonraki aşamada (Hafta 3: Go2 URDF/PD kontrol tablosu ve Hafta 4+: Isaac Lab deneyleri) adil kıyaslamanın ön koşuludur.

## Kaynakça ve Kapsam Notu
- Bu rapor henüz Isaac Lab / `skrl` / `rsl_rl` eğitim koşularını içermemektedir; teorik ve hiperparametre düzeyinde karşılaştırmalı özet niteliğindedir.
- Sutton, R. S., & Barto, A. G. *Reinforcement Learning: An Introduction*.
- OpenAI Spinning Up in Deep RL — VPG, PPO, DDPG, TD3 ve SAC dokümantasyonu.
- Schulman, J., et al. (2017). *Proximal Policy Optimization Algorithms*.
- Haarnoja, T., et al. (2018). *Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor*.
- Fujimoto, S., et al. (2018). *Addressing Function Approximation Error in Actor-Critic Methods* (TD3).
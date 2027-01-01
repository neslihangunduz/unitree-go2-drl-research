# Hafta 2 Raporu — PPO, SAC ve TD3 Karşılaştırması ve Paralel Ölçeklenme

## 1. Kapsam Notu
Bu rapor, Unitree Go2 kontrol hattı öncesi teorik ve hiperparametre düzeyinde karşılaştırmalı özet niteliğindedir; henüz Isaac Lab / `skrl` / `rsl_rl` eğitim koşularını içermez.

## 2. Algoritmik Karşılaştırma ve Hiperparametre Açıklamaları
- **PPO (On-Policy):** Kırpılmış hedef (`clip_coef`) ve GAE (`gae_lambda`) ile çalışır (Schulman vd., 2017). Güncel politikanın verisini kullanır; paralel simülasyonda kararlıdır ancak örnek verimliliği off-policy yöntemlere göre daha düşüktür.
- **SAC (Off-Policy):** Maksimum entropi çerçevesinde stokastik politika ve otomatik entropi katsayısı ($\alpha$) kullanır (Haarnoja vd., 2018); replay buffer ile örnek verimliliği yüksektir.
- **TD3 (Off-Policy):** Deterministik aktör, ikiz kritik, gecikmeli politika güncellemesi (`policy_delay`) ve hedef politika gürültüsü ile aşırı kestirimi azaltır (Fujimoto vd., 2018).

## 3. Hiperparametre Tablosu (Tipik Değerler)
| Algoritma | Öğrenme Oranı (`lr`) | İndirim Faktörü (`gamma`) | Temel Mekanizma / Tipik Değerler |
| :--- | :--- | :--- | :--- |
| PPO | `3e-4` (lineer azalım opsiyonel) | `0.99` | `gae_lambda=0.95`, `clip_coef=0.2`, `ent_coef=0.0`–`0.01` |
| SAC | `3e-4` (aktör/kritik/$\alpha$) | `0.99` | `tau=0.005`, otomatik $\alpha$, replay buffer |
| TD3 | `3e-4` (veya `1e-3` ortama göre) | `0.99` | `tau=0.005`, `policy_delay=2`, hedef gürültüsü `0.2` |

## 4. Unitree Go2 Bağlamında Karşılaştırma
- İlk aşamada paralel ortamlarla kararlı başlangıç için PPO öne çıkar; aktüatör sınırları (`calf`: `45.43 Nm`, `15.70 rad/s`; `hip`/`thigh`: `23.7 Nm`, `30.1 rad/s`) ve enerji/CoT hedefli ince ayarda off-policy alternatifler (SAC/TD3) tampon ve güncelleme oranı (`UTD`) maliyetiyle birlikte değerlendirilmelidir.

## 5. Paralel Off-Policy Ölçeklenme
- *Parallel Q-Learning (2023)* ve *FastTD3 (2025)* bölümleri makale okumaları tamamlandıktan sonra yazılacak ve kaynakçaya eklenecektir.

## 6. Kaynakça
- Schulman, J., vd. (2017). Proximal Policy Optimization Algorithms.
- Haarnoja, T., vd. (2018). Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.
- Fujimoto, S., vd. (2018). Addressing Function Approximation Error in Actor-Critic Methods.
- Sutton, R. S., & Barto, A. G. Reinforcement Learning: An Introduction.
- OpenAI Spinning Up in Deep RL.

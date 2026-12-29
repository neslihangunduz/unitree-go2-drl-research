# Hafta 2 Raporu — PPO, SAC ve TD3 Karşılaştırması ve Paralel Ölçeklenme

## 1. Kapsam Notu
Bu rapor, Unitree Go2 kontrol hattı öncesi teorik ve hiperparametre düzeyinde karşılaştırmalı özet niteliğindedir; henüz Isaac Lab / `skrl` / `rsl_rl` eğitim koşularını içermez.

## 2. Algoritmik Karşılaştırma
- **PPO (On-Policy):** Kırpılmış hedef ve GAE ile çalışır (Schulman vd., 2017). Güncel politikanın ürettiği veriyi kullanır; yüksek paralellikte kararlıdır ancak örnek verimliliği off-policy yöntemlere göre daha düşük olabilir.
- **SAC (Off-Policy):** Maksimum entropi çerçevesinde stokastik politika ve otomatik entropi katsayısı ($\alpha$) kullanır (Haarnoja vd., 2018).
- **TD3 (Off-Policy):** Deterministik aktör, ikiz kritik, gecikmeli politika güncellemesi ve hedef politika gürültüsü ile aşırı kestirimi azaltır (Fujimoto vd., 2018).

## 3. Hiperparametre Tablosu (Tipik Değerler)
| Algoritma | Öğrenme Oranı (`lr`) | İndirim Faktörü (`gamma`) | Temel Mekanizma / Tipik Değerler |
| :--- | :--- | :--- | :--- |
| PPO | `3e-4` (lineer azalım opsiyonel) | `0.99` | `gae_lambda=0.95`, `clip_coef=0.2`, `ent_coef=0.0`–`0.01` |
| SAC | `3e-4` (aktör/kritik/$\alpha$) | `0.99` | `tau=0.005`, otomatik $\alpha$, replay buffer |
| TD3 | `3e-4` (veya `1e-3` ortama göre) | `0.99` | `tau=0.005`, `policy_delay=2`, hedef gürültüsü `0.2` |

## 4. Off-Policy Yöntemlerin Paralel Ölçeklenmesi
Klasik tek-ortam off-policy kabullerinin aksine, GPU üzerinde yüksek paralellikli simülasyonlarda **Parallel Q-Learning (2023)** ve **FastTD3 (2025)** yaklaşımları bellek/tampon yönetimi, güncelleme oranı ve dağıtık değer kestirimiyle off-policy yöntemlerin ölçeklenebilirliğini zorlar. Literatür özeti ve kontrol notları için birincil makale metinlerinin doğrudan doğrulanması esastır.

## 5. Kaynakça
- Schulman, J., vd. (2017). *Proximal Policy Optimization Algorithms*.
- Haarnoja, T., vd. (2018). *Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor*.
- Fujimoto, S., vd. (2018). *Addressing Function Approximation Error in Actor-Critic Methods*.
- Sutton, R. S., & Barto, A. G. *Reinforcement Learning: An Introduction*.
- OpenAI Spinning Up in Deep RL.

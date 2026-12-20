# Hafta 1 Raporu — RL Temelleri ve Sıfırdan PPO (Güncel)

## Bu hafta ne yaptım
- `compute_gae` içinde `done = terminated or truncated` yerine yalnızca `terminated` kullanarak zaman sınırı dolmasından (`truncated`) kaynaklanan değer kestirimi kesilmesini düzelttim.
- `CartPole-v1` (100,000 adım) üzerinde sıfırdan PPO (1 ortam, `num_steps=512`) ile CleanRL-tarzı vektörleştirilmiş PPO (4 ortam, `num_steps=128`) yapılarını **eşit parti büyüklüğünde (`batch_size=512`)** ve **3 tohumla (`[42, 100, 202]`)** karşılaştırdım.
- Tüm deneyleri tek komutla yeniden üretmek için kök dizine `main.py` betiğini ve `.gitignore` dosyasını ekledim; `requirements.txt` dosyasını yalnızca temel paketlerle sınırlandırdım.

## Ne buldum (grafik/tablo ile)
| Deney / Ortam | Adım ve Tohum | Parti Büyüklüğü | Son Ödül (Ort. ± SS) |
| :--- | :--- | :--- | :--- |
| CartPole-v1 (Sıfırdan PPO) | 100,000, `[42, 100, 202]` | 512 (1 x 512) | 424.33 ± 107.01 |
| CartPole-v1 (CleanRL-Tarzı PPO) | 100,000, `[42, 100, 202]` | 512 (4 x 128) | 500.00 ± 0.00 |
| LunarLander-v3 | Planlandı (`--with-lunarlander`) | 1024 (1 x 1024) | Bu koşuda çalıştırılmadı; bir sonraki adımda eklenecek. |

- `outputs/cartpole_v1_ppo_scratch.png` — CartPole-v1 sıfırdan PPO öğrenme eğrisi (`ort ± ss`, `3` tohum)
- `outputs/cartpole_comparison.png` — Sıfırdan PPO vs. CleanRL-tarzı PPO karşılaştırması (`batch_size=512`, `3` tohum)

## Nerede takıldım ve gelecek hafta planım
- **Truncation neden önemli?** Bölümün `truncated=True` ile bitmesi ajanın başarısız olduğu anlamına gelmez; 500 adımlık ufuk sınırına ulaşılmıştır. `truncated` anında kritik ağının (`critic`) değer kestirimini sıfırlamak hedef getiriyi (`returns`) aşağı çekerek değer fonksiyonunu yanlış yönlendirir; bu nedenle GAE aktarımında yalnızca `terminated` kullanılmalıdır.
- Kurulu `cleanrl` paketindeki eski `gym` bağımlılığı nedeniyle karşılaştırmayı `gymnasium.vector.SyncVectorEnv` ile kurguladım.
- Gelecek adımda `LunarLander-v3` (~1M adım) eğitimini tamamlayıp Sutton & Barto okumalarına devam edeceğim; ardından **Hafta 2** kapsamında PPO, SAC ve TD3 karşılaştırma raporu ve hiperparametre tablosunu hazırlayacağım.

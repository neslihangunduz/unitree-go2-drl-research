# Hafta 1 Raporu — RL Temelleri ve Sifirdan PPO (Guncel)

## Bu hafta ne yaptim
- `compute_gae` icinde `done = terminated or truncated` yerine yalnizca `terminated` kullanarak zaman siniri dolmasindan (`truncated`) kaynaklanan deger kestirimi kesilmesini duzelttim.
- `CartPole-v1` (100,000 adim) uzerinde sifirdan PPO (1 ortam, `num_steps=512`) ile CleanRL-tarzi vektorlestirilmis PPO (4 ortam, `num_steps=128`) yapilarini **esit parti buyuklugunde (`batch_size=512`)** ve **3 tohumla (`[42, 100, 202]`)** karsilastirdim.
- Tum deneyleri tek komutla yeniden uretmek icin `main.py` betigini ve `hafta1_ppo/` teslim paketini hazirladim.

## Ne buldum (grafik/tablo ile)
| Deney / Ortam | Adim ve Tohum | Parti Buyuklugu | Son Odul (Ort. ± SS) |
| :--- | :--- | :--- | :--- |
| CartPole-v1 (Sifirdan PPO) | 100,000, `[42, 100, 202]` | 512 (1 x 512) | 424.33 ± 107.01 |
| CartPole-v1 (CleanRL-Tarzi PPO) | 100,000, `[42, 100, 202]` | 512 (4 x 128) | 500.00 ± 0.00 |
| LunarLander-v3 | 1,000,000, `[42, 100, 202]` | 1024 (1 x 1024) | Bu calismada `--with-lunarlander` secenegi verilmedi; onceki grafik korunuyor. |

- `outputs/cartpole_v1_ppo_scratch.png` — CartPole-v1 sifirdan PPO ogrenme egrisi (`ort ± ss`, `3` tohum)
- `outputs/cartpole_comparison.png` — Sifirdan PPO vs. CleanRL-tarzi PPO karsilastirmasi (`batch_size=512`, `3` tohum)


## Nerede takildim ve gelecek hafta planim
- **Truncation neden onemli?** Bolumun `truncated=True` ile bitmesi ajanin basarisiz oldugu anlamina gelmez; 500 adimlik ufuk sinirina ulasilmistir. `truncated` aninda kritik aginin (`critic`) deger kestirimini sifirlamak hedef getiriyi (`returns`) asagi cekerek deger fonksiyonunu yanlis yonlendirir; bu nedenle GAE aktariminda yalnizca `terminated` kullanilmalidir.
- Kurulu `cleanrl` paketindeki eski `gym` bagimliligi nedeniyle karsilastirmayi `gymnasium.vector.SyncVectorEnv` ile kurguladim.
- Gelecek adimda Sutton & Barto okumalarina devam edip **Hafta 2** kapsaminda PPO, SAC ve TD3 karsilastirma raporu ve hiperparametre tablosunu hazirlayacagim.

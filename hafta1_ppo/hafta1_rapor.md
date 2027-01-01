# Hafta 1 Raporu — PPO Temelleri, Truncation/Autoreset ve Çoklu Tohum Değerlendirme

## 1. Depo Mimarisi ve Yöntem
- PPO çekirdeği tek kaynak olarak `src/ppo_scratch.py` modülünde tutulmuş; `main.py` yalnızca CLI parametrelerini alıp eğitim fonksiyonlarını içe aktaracak şekilde sadeleştirilmiştir.
- Bağımlılıklar `requirements.txt` içinde (`torch`, `gymnasium[box2d]`, `numpy`, `matplotlib`) tanımlanmıştır.
- Değerlendirme metriği her tohum için **son 20 bölüm ortalaması** (`mean_last_20`), tablo özetleri ise 3 tohum (`[42, 100, 202]`) üzerinden **`ort ± ss`** biçimindedir.
- **GAE ve Autoreset:** Avantaj birikimi hem `terminated` hem de `truncated` anında kesilmiştir. Bootstrap değeri `terminated` için `0`, `truncated` için ise ortam sıfırlanmadan önceki son gözlemin kritik kestirimi olan `V(s_son)` alınmıştır.

## 2. Deney Sonuçları (Son 20 Bölüm Ortalaması)
| Ortam | Yapı / Ayar | Bütçe (Adım) | Tohumlar | Sonuç (`ort ± ss`) | Durum |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `CartPole-v1` | Tek ortam (`1x512`) | 100,000 | `[42, 100, 202]` | `396.30 ± 86.02` | Yüksek varyans |
| `CartPole-v1` | Vektörleştirilmiş (`4x128`) | 100,000 | `[42, 100, 202]` | `456.90 ± 3.92` | Kararlı ve yüksek |
| `LunarLander-v3` | Tek ortam (`1x1024`, `gamma=0.99`, `gae_lambda=0.95`) | 1,000,000 | `[42, 100, 202]` | `26.42 ± 111.57` | **Henüz çözülmedi** (eşik: +200) |
| `LunarLander-v3` | Vektörleştirilmiş (`4x256`, `gamma=0.999`, `gae_lambda=0.98`) | 200,000 | `[42, 100, 202]` | `-2.23 ± 2.75` | **Henüz çözülmedi** (sıfır civarı plato) |

*Ham çıktılar ve grafikler:* `outputs/cartpole_v1_ppo_scratch.png`, `outputs/cartpole_comparison.png`, `outputs/lunarlander_v3_ppo_scratch.png`, `outputs/lunarlander_summary.json`, `outputs/lunarlander_seed_{42,100,202}.json`, `outputs/lunarlander_vec_retry.json`.

## 3. LunarLander-v3 Analizi
- **Görev durumu:** İlk 1M adımlık tek-ortam koşusunda elde edilen `26.42 ± 111.57` ortalaması `+200` çözüm eşiğinin oldukça altındadır; **görev henüz çözülmemiştir.**
- **Tohum dağılımı (1M adım):** `seed=42`: `-123.14`, `seed=100`: `57.62`, `seed=202`: `144.76`. Özellikle `seed=42` koşusunda bölümlerin çoğu 1000 adım (`truncated`) sınırında sonlanmıştır.
- **Video incelemesi:** Kontrol amaçlı alınan rastgele politika kaydında (`outputs/lunarlander_seed42_videos/`) bölümler `[121, 83, 105]` adımda erken düşüş/çarpma ile (`truncated=0`, ödüller `[-443.15, -121.66, -254.15]`) bitmiştir.
- ** GIF kayıtları:
![seed42 ep0](outputs/lunarlander_seed42_frames/seed42_check-episode-0.gif) ![seed42 ep1](outputs/lunarlander_seed42_frames/seed42_check-episode-1.gif) ![seed42 ep2](outputs/lunarlander_seed42_frames/seed42_check-episode-2.gif)
- **Yeniden deneme (`gamma=0.999`, `gae_lambda=0.98`, `num_envs=4`):** 200k adımlık hızlı doğrulama koşusunda `seed=42`: `-4.87`, `seed=100`: `-3.39`, `seed=202`: `1.55` elde edilmiştir (`-2.23 ± 2.75`). Kısa bütçede de görev çözülmemiş, ancak tohumlar arası varyans belirgin biçimde daralmıştır.

## 4. Çıkarımlar
- `CartPole-v1` üzerinde eşit parti büyüklüğünde (`batch=512`) vektörleştirilmiş eğitim (`4x128`), tek ortama (`1x512`) kıyasla standart sapmayı `86.02`'den `3.92`'ye düşürmüştür.
- `LunarLander-v3` gibi daha uzun ufuklu ve seyrek ödüllü görevlerde sabit öğrenme oranı ve temel PPO ayarları yüksek varyans üretmektedir. Sonraki aşamada off-policy yöntemler ve Unitree Go2 için paralel simülasyon (Isaac Lab) hattına geçilecektir.

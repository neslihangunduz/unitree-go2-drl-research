# Hafta 1 Raporu — PPO Sıfırdan Uygulama ve Karşılaştırma

## 1. Mimari
Tüm eğitim mantığı tek kaynak olarak `src/ppo_scratch.py` içinde tutulur; `main.py` yalnızca CLI parametrelerini alıp eğitim fonksiyonlarını çağırır. GAE hesabında `terminated` ve `truncated` ayrı ele alınır, `autoreset` sınırlarında bootstrap doğru uygulanır.

## 2. Deney Sonuçları (Son 20 Bölüm Ortalaması)
| Ortam | Yapı / Ayar | Adım | Tohumlar | Sonuç (ort ± ss) | Durum |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `CartPole-v1` | Tek ortam (`1x512`) | 100k | 3 tohum | `396.30 ± 86.02` | Yüksek varyans |
| `CartPole-v1` | Vektörleştirilmiş (`4x128`) | 100k | 3 tohum | `456.90 ± 3.92` | Daha kararlı ve yüksek |
| `LunarLander-v3` | PPO scratch (3 tohum) | 1M | `[42, 100, 202]` | `26.42 ± 111.57` | **Henüz çözülmedi** (eşik: +200) |

## 3. LunarLander-v3 Değerlendirmesi
Ortalama `26.42 ± 111.57` skoru görevin henüz çözülmediğini göstermektedir. Özellikle `seed=42` koşusunda bölümlerin çoğu 1000 adım sınırında sonlanmaktadır. Yeni deneme (`gamma=0.999`, `gae_lambda=0.98`, çoklu ortam) ve video incelemesi eklenecektir.

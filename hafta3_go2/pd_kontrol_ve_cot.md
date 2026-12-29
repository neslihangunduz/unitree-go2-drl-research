# PD Kontrol ve Cost of Transport (CoT) Analiz Notları

## 1. Eklem Uzayı PD Kontrol Yasası
RL politikası doğrudan ham akım yerine genellikle hedef eklem konumu $q_{\text{des}}$ (veya $\Delta q$) üretir; düşük seviyeli kontrolör torku şu biçimde hesaplar:

$$\tau = k_p (q_{\text{des}} - q) + k_d (\dot{q}_{\text{des}} - \dot{q})$$

- **Sim-to-Real etkisi:** Yüksek $k_p$ referans takibini sıkılaştırır ama temas titreşimini ve aktüatör doygunluğunu artırır; $k_d$ sönümleme sağlar.
- **Kırpma / güvenlik:** Hesaplanan $\tau$ ve $\dot{q}$ değerleri URDF/donanım limitleriyle sınırlandırılmalıdır.

## 2. Mekanik Güç ve CoT Bağlantısı
Anlık mekanik güç $P(t) = \sum_{i=1}^{12} \tau_i(t)\,\dot{q}_i(t)$ (veya pozitif iş/ısı kaybı modeli, donanım tarafında batarya/inverter verimiyle birlikte) üzerinden boyutsuz taşıma maliyeti:

$$\text{CoT} = \frac{E}{m\,g\,d}$$

- $E$: incelenen mesafe boyunca harcanan enerji (J), $m$: robot kütlesi (kg), $g$: yerçekimi ivmesi, $d$: kat edilen yatay mesafe (m).
- **Hakem notu:** Rejeneratif frenleme (negatif $\tau \dot{q}$) simülasyonda gerçek batarya geri kazanımı gibi modellenmiyorsa $\max(\tau \dot{q}, 0)$ veya $\tau^2$ tabanlı ısı kaybı ayrımı raporda belirtilmelidir.

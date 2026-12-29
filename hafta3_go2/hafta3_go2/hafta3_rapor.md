# Hafta 3 Raporu — Unitree Go2 URDF, Aktüatör Analizi ve PD/CoT Çerçevesi

## 1. Kapsam
Bu aşama, Hafta 1–2'deki PPO/off-policy temellerini 12-DOF dört ayaklı Unitree Go2 kinematik/aktüatör yapısına bağlayan statik analiz ve kontrol tasarımı raporudur.

## 2. Teslim İçeriği
- `eklem_aktuator_tablosu.md`: 4 bacak × 3 eklem (`hip`, `thigh`, `calf`) için URDF doğrulama şablonu.
- `pd_kontrol_ve_cot.md`: PD tork yasası, sim-to-real sönümleme etkisi ve CoT tanımı.

## 3. Teslim Öncesi Hızlı Kontrol
- Resmi Go2 URDF/XML dosyasından `<axis>`, `<limit effort=... velocity=... lower=... upper=.../>` satırlarını tabloya işle.
- Kullanılan simülasyon/config dosyasındaki `kp`, `kd` ve kontrol frekansını (`dt`, decimation) not düş.
- Henüz donanım/Isaac Lab koşusu yapılmadıysa bunu **Gelecek Çalışma** altında net ayır.

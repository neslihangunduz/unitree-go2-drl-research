# Hafta 3 Raporu — Unitree Go2 URDF Doğrulaması, PD Kontrol ve CoT Çerçevesi

## 1. URDF Doğrulaması ve Temel Bulgular
Unitree Go2 modelinin 12 hareketli eklemi `go2_description.urdf` dosyası XML ayrıştırmasıyla doğrudan okunmuş ve resmi eklem sınırlarıyla birebir eşleştiği doğrulanmıştır (`eklem_aktuator_tablosu.md`).

İnceleme sonucunda iki önemli yapısal fark öne çıkmıştır:
- **Ön/arka `thigh_joint` açı asimetrisi:** Ön bacaklarda (`FR`, `FL`) `thigh_joint` sınırı `[-1.5708, 3.4907]` rad iken arka bacaklarda (`RR`, `RL`) `[-0.5236, 4.5379]` rad aralığındadır.
- **Baldır (`calf`) aktüatör sınırı farkı:** `hip` ve `thigh` eklemlerinde tork limiti `23.7 Nm` ve hız limiti `30.1 rad/s` iken `calf` eklemlerinde tork limiti **`45.43 Nm`**, hız limiti **`15.70 rad/s`** olarak tanımlanmıştır.

## 2. Baldır (`calf`) Eklemi Neden Daha Yüksek Tork ve Daha Düşük Hız Limitine Sahiptir?
Baldır eklemi yere en yakın kinematik zincirde yer aldığından, duruş (stance) fazında gövde ağırlığının taşınması, zıplama/itki üretimi ve iniş darbe yüklerinin karşılanmasında en yüksek tork talebine maruz kalır. Bu ihtiyacı aynı motor sınıfıyla karşılamak için baldır ekleminde daha yüksek redüksiyon (dişli) oranı kullanılır. Yüksek redüksiyon oranı, çıkış torkunu yaklaşık redüksiyon oranı kadar artırırken maksimum açısal hızı ters orantılı olarak düşürür. Bu nedenle `calf` eklemlerinin tork sınırı yaklaşık iki katına çıkarken (`23.7` → `45.43 Nm`), hız sınırı yaklaşık yarıya inmektedir (`30.1` → `15.70 rad/s`).

## 3. PD Kontrol, Isaac Lab Parametreleri ve CoT Tanımı
- **CoT hesabı:** Enerji verimliliği karşılaştırmalarında mekanik güç $P(t) = \sum_{i=1}^{12} |\tau_i(t)\,\dot{q}_i(t)|$ ve boyutsuz taşıma maliyeti $\text{CoT} = E / (mgd)$ olarak kullanılacaktır (`pd_kontrol_ve_cot.md`).
- **Isaac Lab yapılandırması:** `kp`, `kd` kazançları ve kontrol frekansı (`dt` / `decimation`), Isaac Sim ve Isaac Lab kurulumu tamamlandığında doğrudan `UNITREE_GO2_CFG` dosyasından okunacak ve kullanılan **Isaac Lab sürümüyle birlikte** buraya eklenecektir.

## 4. Sonraki Adım
Isaac Sim ve Isaac Lab kurulumunun tamamlanmasının ardından Go2'nin düz zemin hazır eğitimi çalıştırılacak; öğrenme eğrisi ve kısa bir değerlendirme videosu paylaşılacaktır.

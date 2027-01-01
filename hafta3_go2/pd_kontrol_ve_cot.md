# Unitree Go2 PD Kontrol ve Cost of Transport (CoT) Notları

## 1. Eklem Seviyesinde PD Kontrol
Simülasyonda ve gerçek donanımda politika genellikle hedef eklem açılarını ($q_d$) üretir; düşük seviyeli PD kontrolör bu hedefleri eklem torklarına ($\tau$) dönüştürür:

$$\tau_i(t) = k_p\,(q_{d,i}(t) - q_i(t)) + k_d\,(\dot{q}_{d,i}(t) - \dot{q}_i(t))$$

Üretilen tork, `go2_description.urdf` içindeki eklem sınırlarına göre kırpılır:
- `hip` ve `thigh` eklemleri: $|\tau| \le 23.7\text{ Nm}$, $|\dot{q}| \le 30.1\text{ rad/s}$
- `calf` eklemleri: $|\tau| \le 45.43\text{ Nm}$, $|\dot{q}| \le 15.70\text{ rad/s}$

*(Not: `kp`, `kd` kazançları ve kontrol frekansı URDF'de yer almadığından Isaac Lab Go2 yapılandırmasından ayrıca alınıp sürüm bilgisiyle birlikte rapora işlenecektir.)*

## 2. Mekanik Güç ve Taşıma Maliyeti (CoT)
Bu çalışmada anlık mekanik güç, tüm 12 eklem üzerinden mutlak iş hızlarının toplamı olarak hesaplanır:

$$P(t) = \sum_{i=1}^{12} |\tau_i(t)\,\dot{q}_i(t)|$$

Belirli bir $[0, T]$ hareket aralığındaki toplam mekanik enerji $E = \int_0^T P(t)\,dt$ üzerinden boyutsuz Taşıma Maliyeti (Cost of Transport, CoT):

$$\text{CoT} = \frac{E}{m\,g\,d}$$

Burada $m$ robotun toplam kütlesini, $g$ yerçekimi ivmesini ($9.81\text{ m/s}^2$) ve $d$ aynı sürede kat edilen yatay mesafeyi temsil eder. Mutlak değer kullanımı, frenleme/negatif iş sırasında enerjinin geri kazanılmadığını varsayan muhafazakâr bir enerji ölçüsü verir.

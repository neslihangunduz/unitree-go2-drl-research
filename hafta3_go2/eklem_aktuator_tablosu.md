# Unitree Go2 URDF Eklem ve Aktüatör Tablosu

> Kaynak: `go2_description.urdf` (`unitree_ros` / `go2_description`) XML ayrıştırmasıyla doğrulanmıştır. `kp` ve `kd` kazançları URDF'de yer almadığından kontrol/eğitim config dosyasından ayrıca doğrulanmalıdır.

| Bacak | Eklem Adı | Eksen (`xyz`) | Alt/Üst Limit (rad) | Tork Limiti (Nm) | Hız Limiti (rad/s) | Aktüatör / PD Notu |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FR | `FR_hip_joint` | `1 0 0` | `[-1.0472, 1.0472]` | `23.7` | `30.1` | `kp`, `kd` config'den |
| FR | `FR_thigh_joint` | `0 1 0` | `[-1.5708, 3.4907]` | `23.7` | `30.1` | `kp`, `kd` config'den |
| FR | `FR_calf_joint` | `0 1 0` | `[-2.7227, -0.83776]` | `45.43` | `15.70` | `kp`, `kd` config'den |
| FL | `FL_hip_joint` | `1 0 0` | `[-1.0472, 1.0472]` | `23.7` | `30.1` | `kp`, `kd` config'den |
| FL | `FL_thigh_joint` | `0 1 0` | `[-1.5708, 3.4907]` | `23.7` | `30.1` | `kp`, `kd` config'den |
| FL | `FL_calf_joint` | `0 1 0` | `[-2.7227, -0.83776]` | `45.43` | `15.70` | `kp`, `kd` config'den |
| RR | `RR_hip_joint` | `1 0 0` | `[-1.0472, 1.0472]` | `23.7` | `30.1` | `kp`, `kd` config'den |
| RR | `RR_thigh_joint` | `0 1 0` | `[-0.5236, 4.5379]` | `23.7` | `30.1` | `kp`, `kd` config'den |
| RR | `RR_calf_joint` | `0 1 0` | `[-2.7227, -0.83776]` | `45.43` | `15.70` | `kp`, `kd` config'den |
| RL | `RL_hip_joint` | `1 0 0` | `[-1.0472, 1.0472]` | `23.7` | `30.1` | `kp`, `kd` config'den |
| RL | `RL_thigh_joint` | `0 1 0` | `[-0.5236, 4.5379]` | `23.7` | `30.1` | `kp`, `kd` config'den |
| RL | `RL_calf_joint` | `0 1 0` | `[-2.7227, -0.83776]` | `45.43` | `15.70` | `kp`, `kd` config'den |

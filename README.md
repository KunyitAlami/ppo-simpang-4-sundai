# Optimasi Lampu Lalu Lintas Simpang Sungai Andai dengan PPO

Simulasi dan training agen Reinforcement Learning (PPO) untuk mengatur lampu lalu lintas empat lengan di Simpang Sungai Andai, Banjarmasin, menggunakan SUMO.

Tiga desain ruang aksi dibandingkan dengan fixed-time:

| Mode          | Yang diatur agen                                              | Action space            |
| ------------- | ------------------------------------------------------------- | ----------------------- |
| `fase`        | pilih lengan yang hijau, tiap 5 detik                         | `Discrete(4)`           |
| `fase_durasi` | pilih lengan yang hijau dan durasi lampu hijau (5-30 detik)   | `MultiDiscrete([4, 6])` |
| `durasi`      | urutan fase sama seperti fixed time, pilih durasi lampu hijau | `Discrete(6)`           |

## Hasil

Rata-rata dari 5 seed simulasi (1, 7, 16, 23, 39).

| Metode                                                                               | Waktu tunggu (s) | Antrean (kendaraan) | Rata-rata tunggu maksimum (s) |
| ------------------------------------------------------------------------------------ | ---------------- | ------------------- | ----------------------------- |
| PPO `fase`                                                                           | 10,26            | 4,15                | 80                            |
| PPO `fase_durasi`                                                                    | 10,64            | 4,31                | 96                            |
| PPO `durasi`                                                                         | 12,95            | 5,23                | 147                           |
| Fixed-time 5 s (tambahan untuk menyesuaikan ke perpindahan fase agen setiap 5 detik) | 16,50            | 6,66                | 260                           |
| Fixed-time 30 s                                                                      | 32,61            | 13,10               | 181                           |

## Durasi Awal

| Fase                  | Durasi   |
| --------------------- | -------- |
| Lampu Hijau           | 30 Detik |
| Lampu Kuning          | 2 Detik  |
| Lampu Merah (All-Red) | 1 Detik  |

## Instalasi

Butuh Python 3.

```bash
pip install eclipse-sumo==1.27.0 libsumo==1.27.0 stable-baselines3 gymnasium
```

## Cara menjalankan

Jalankan dari folder proyek.

```bash
python train.py       # latih ketiga mode, 100.000 timestep per mode
python evaluate.py    # bandingkan model dengan fixed-time 30 detik
```

`train.py` menimpa isi folder `hasil/`. Salin dulu kalau ingin disimpan.

## Struktur

| File                      | Isi                                  |
| ------------------------- | ------------------------------------ |
| `env.py`                  | environment Gymnasium                |
| `state.py`                | observasi 13 nilai                   |
| `action.py`               | penerjemah action dan transisi lampu |
| `reward.py`               | reward waktu tunggu dan antrean      |
| `train.py`                | training PPO dan pencatatan CSV      |
| `evaluate.py`             | evaluasi model                       |
| `cek_fixed.py`            | pengujian durasi fixed-time          |
| `hitung_ref.py`           | menghitung `W_REF` dan `Q_REF`       |
| `mapSundai.net.xml`       | jaringan jalan                       |
| `mapSundaiDemand.rou.xml` | demand kendaraan                     |
| `mapSundai.sumocfg`       | konfigurasi SUMO                     |

Keluaran:

```
hasil/
├── fase/, fase_durasi/, durasi/   # model, VecNormalize, CSV training
└── evaluasi/                      # detail.csv, ringkasan.csv
```

## Desain

- **State:** antrean dan akumulasi waktu tunggu per lengan (8), one-hot fase hijau (4), lama hijau (1).
- **Reward per detik:** `-(0.5 * waktu_tunggu / W_REF + 0.5 * antrean / Q_REF)`. Nilai acuan diambil dari fixed-time 30 detik.
- **Transisi:** kuning 2 s, all-red 1 s, kuning 2 s.
- **Algoritma:** PPO (`MlpPolicy`) dengan `VecNormalize`.

## Data

- Peta: © kontributor [OpenStreetMap](https://www.openstreetmap.org/copyright).
- Volume: ATCS Kota Banjarmasin, Jembatan Sungai Andai 208 dan 412 kendaraan/jam per arah --> (https://atcs.banjarmasinkota.go.id/)..

## Batasan

- Hanya satu lengan yang punya data lapangan. Tiga lengan lain (412 kendaraan/jam) dan proporsi belok 25/50/25 adalah asumsi.
- Evaluasi memakai demand yang sama dengan training, dan tiap mode baru dilatih sekali.
- Kecepatan ruas masih bawaan konversi peta (hingga 100 km/jam).
- Hijau 5 detik di bawah batas 10 detik yang disarankan MKJI 1997.

## Penulis

Ghani Mudzakir
@ghanimdzkr
ghanimdzkr3@gmail.com

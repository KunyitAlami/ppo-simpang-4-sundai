import csv
import os
import statistics

import libsumo as lb
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize

from env import SimpangEnv

SEEDS = [1, 7, 16, 23, 39]
DAFTAR_MODE = ["fase", "fase_durasi", "durasi"]
JALUR = ["sundaiKeluar_0", "banuaAnyarKeluar_0", "suldamKeluar_0", "suldamKayuTangiKeluar_0"]
FOLDER = os.path.join("hasil", "evaluasi")

data = {}
step_asli = lb.simulationStep


def kosongkan():
    data.update(tunggu={}, henti=set(), jumlah_henti={}, antrean=[], sampai=0)


def step_dan_catat():
    step_asli()
    antrean = 0
    for lane in JALUR:
        antrean += lb.lane.getLastStepHaltingNumber(lane)
    data["antrean"].append(antrean)
    data["sampai"] += lb.simulation.getArrivedNumber()
    for v in lb.vehicle.getIDList():
        data["tunggu"][v] = lb.vehicle.getAccumulatedWaitingTime(v)
        kecepatan = lb.vehicle.getSpeed(v)
        if kecepatan < 0.1 and v not in data["henti"]:
            data["henti"].add(v)
            data["jumlah_henti"][v] = data["jumlah_henti"].get(v, 0) + 1
        elif kecepatan > 2.0:
            data["henti"].discard(v)
    data["belum_masuk"] = len(lb.simulation.getPendingVehicles())


lb.simulationStep = step_dan_catat


def ringkas():
    tunggu = list(data["tunggu"].values())
    return {
        "rata_waktu_tunggu": statistics.mean(tunggu),
        "maks_waktu_tunggu": max(tunggu),
        "rata_antrean": statistics.mean(data["antrean"]),
        "maks_antrean": max(data["antrean"]),
        "rata_jumlah_henti": sum(data["jumlah_henti"].values()) / len(tunggu),
        "throughput": data["sampai"],
        "belum_masuk": data["belum_masuk"],
    }


def uji_fixed_time(seed):
    env = SimpangEnv("durasi")
    env.reset(seed=seed)
    kosongkan()
    selesai = False
    while not selesai:
        _, _, _, selesai, _ = env.step(5)
    env.close()
    return ringkas()


def uji_ppo(mode, seed):
    folder = os.path.join("hasil", mode)
    env = DummyVecEnv([lambda: SimpangEnv(mode)])
    env = VecNormalize.load(os.path.join(folder, f"vecnorm_{mode}.pkl"), env)
    env.training = False
    env.norm_reward = False
    model = PPO.load(os.path.join(folder, f"ppo_{mode}"), device="cpu")

    env.seed(seed)
    obs = env.reset()
    kosongkan()
    selesai = False
    while not selesai:
        action, _ = model.predict(obs, deterministic=True)
        obs, _, dones, _ = env.step(action)
        selesai = dones[0]
    hasil = ringkas()
    env.close()
    return hasil


def simpan(nama_file, baris):
    with open(os.path.join(FOLDER, nama_file), "w", newline="") as file:
        penulis = csv.DictWriter(file, fieldnames=baris[0].keys())
        penulis.writeheader()
        penulis.writerows(baris)


if __name__ == "__main__":
    os.makedirs(FOLDER, exist_ok=True)
    detail, ringkasan = [], []

    for metode in ["fixed_time"] + DAFTAR_MODE:
        hasil_metode = []
        for seed in SEEDS:
            hasil = uji_fixed_time(seed) if metode == "fixed_time" else uji_ppo(metode, seed)
            hasil_metode.append(hasil)
            detail.append({"metode": metode, "seed": seed, **hasil})
            print(metode, seed, hasil)

        baris = {"metode": metode}
        for kunci in hasil_metode[0]:
            nilai = [h[kunci] for h in hasil_metode]
            baris[f"{kunci}_mean"] = round(statistics.mean(nilai), 2)
            baris[f"{kunci}_std"] = round(statistics.stdev(nilai), 2)
        ringkasan.append(baris)

    simpan("detail.csv", detail)
    simpan("ringkasan.csv", ringkasan)
import libsumo as lb
import csv
import os
from collections import Counter, deque

from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize

from env import SimpangEnv

DAFTAR_MODE = ["fase", "fase_durasi", "durasi"]
TOTAL_TIMESTEPS = 100_000
JENDELA_RATA_RATA = 10
NAMA_FASE = ["sundai", "banuaAnyar", "suldam", "kayuTangi"]
DURASI = [5, 10, 15, 20, 25, 30]


def nama_action(mode):
    if mode == "fase":
        return NAMA_FASE
    if mode == "durasi":
        return [f"durasi_{d}" for d in DURASI]
    return [f"{f}_{d}" for f in NAMA_FASE for d in DURASI]


def tulis_csv(path, baris, mode="a"):
    with open(path, mode, newline="") as file:
        csv.writer(file).writerow(baris)


class CatatCSV(BaseCallback):
    def __init__(self, mode, folder):
        super().__init__()
        self.mode = mode
        self.folder = folder
        self.kolom_action = nama_action(mode)
        self.hitung_action = Counter()
        self.reward_terakhir = deque(maxlen=JENDELA_RATA_RATA)
        self.episode = 0
        self.update = 0

        self.header("reward.csv", ["episode", "timestep", "reward", "moving_average_reward"])
        self.header("action.csv", ["episode", "total_keputusan"] + self.kolom_action)
        for nama in ["entropy", "value_loss", "approx_kl"]:
            self.header(f"{nama}.csv", ["update", "timestep", nama])

    def header(self, nama_file, kolom):
        tulis_csv(os.path.join(self.folder, nama_file), kolom, "w")

    def baris(self, nama_file, isi):
        tulis_csv(os.path.join(self.folder, nama_file), isi)

    def _on_step(self):
        action = self.locals["actions"][0]
        if self.mode == "fase_durasi":
            indeks = int(action[0]) * len(DURASI) + int(action[1])
        else:
            indeks = int(action)
        self.hitung_action[indeks] += 1

        info = self.locals["infos"][0]
        if "episode" in info:
            self.episode += 1
            reward = info["episode"]["r"]
            self.reward_terakhir.append(reward)
            rata = sum(self.reward_terakhir) / len(self.reward_terakhir)
            self.baris("reward.csv", [self.episode, self.num_timesteps, reward, rata])

            jumlah = [self.hitung_action[i] for i in range(len(self.kolom_action))]
            self.baris("action.csv", [self.episode, sum(jumlah)] + jumlah)
            self.hitung_action.clear()
        return True

    def catat_training(self):
        nilai = self.model.logger.name_to_value
        if "train/approx_kl" not in nilai:
            return
        self.update += 1
        data = {
            "entropy": -nilai["train/entropy_loss"],
            "value_loss": nilai["train/value_loss"],
            "approx_kl": nilai["train/approx_kl"],
        }
        for nama, angka in data.items():
            self.baris(f"{nama}.csv", [self.update, self.num_timesteps, angka])

    def _on_rollout_start(self):
        self.catat_training()

    def _on_training_end(self):
        self.catat_training()


def latih(mode):
    folder = os.path.join("hasil", mode)
    os.makedirs(folder, exist_ok=True)

    env = DummyVecEnv([lambda: Monitor(SimpangEnv(mode))])
    env = VecNormalize(env, norm_obs=True, norm_reward=True)

    model = PPO("MlpPolicy", env, verbose=1, seed=42)
    model.learn(total_timesteps=TOTAL_TIMESTEPS, callback=CatatCSV(mode, folder))

    model.save(os.path.join(folder, f"ppo_{mode}"))
    env.save(os.path.join(folder, f"vecnorm_{mode}.pkl"))
    env.close()


if __name__ == "__main__":
    for mode in DAFTAR_MODE:
        latih(mode)
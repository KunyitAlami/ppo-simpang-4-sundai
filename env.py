import gymnasium as gym
import numpy as np
import libsumo as lb
from gymnasium import spaces
from state import state
from action import (lampu_merah, urutan_fase_hijau, action_fase_5_detik,
                    action_fase_durasi, action_durasi_only, jalankan_action)

SUMO_CONFIG = "mapSundai.sumocfg"
WAKTU_SIMULASI = 3600
UKURAN_STATE = 13

class SimpangEnv(gym.Env):
    def __init__(self, mode="fase_durasi"):
        self.mode = mode

        if mode == "fase":
            self.action_space = spaces.Discrete(4)
        elif mode == "fase_durasi":
            self.action_space = spaces.MultiDiscrete([4, 6])
        elif mode == "durasi":
            self.action_space = spaces.Discrete(6)
        else:
            raise ValueError("mode harus: fase, fase_durasi, atau durasi")

        self.observation_space = spaces.Box(low=0, high=np.inf, shape=(UKURAN_STATE,), dtype=np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        if seed is None:
            seed = int(self.np_random.integers(100000))

        lb.close()
        lb.start(["sumo", "-c", SUMO_CONFIG, "--seed", str(seed),
                  "--waiting-time-memory", str(WAKTU_SIMULASI),
                  "--no-step-log", "--no-warnings"])

        self.fase_sekarang = 0
        lb.trafficlight.setPhase(lampu_merah, urutan_fase_hijau[self.fase_sekarang])
        return state(), {}

    def step(self, action):
        if self.mode == "fase":
            fase_baru, lama = action_fase_5_detik(int(action))
        elif self.mode == "fase_durasi":
            fase_baru, lama = action_fase_durasi(int(action[0]), int(action[1]))
        else:
            fase_baru, lama = action_durasi_only(self.fase_sekarang, int(action))

        total_reward = jalankan_action(self.fase_sekarang, fase_baru, lama)
        self.fase_sekarang = fase_baru

        terminated = False
        truncated = lb.simulation.getTime() >= WAKTU_SIMULASI
        return state(), float(total_reward), terminated, truncated, {}

    def close(self):
        lb.close()
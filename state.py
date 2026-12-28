
import libsumo as lb
import numpy as np

# Konfigurasi persimpangan
lampu_merah = "simpang4Sundai"

jalur_masuk_lampu_merah = [
    "sundaiKeluar_0",
    "banuaAnyarKeluar_0",
    "suldamKeluar_0",
    "suldamKayuTangiKeluar_0"
]

urutan_fase_hijau = [14, 2, 6, 10]

def state():
    observation = []

    for lane in jalur_masuk_lampu_merah:
        queue_length = lb.lane.getLastStepHaltingNumber(lane)
        semua_kendaraan = lb.lane.getLastStepVehicleIDs(lane)
        accumulative_waiting_time = 0

        for kendaraan in semua_kendaraan:
            kecepatan = lb.vehicle.getSpeed(kendaraan)

            if kecepatan < 0.1:
                accumulative_waiting_time += (lb.vehicle.getAccumulatedWaitingTime(kendaraan))

        observation.append(queue_length)
        observation.append(accumulative_waiting_time)

    fase_sekarang = lb.trafficlight.getPhase(lampu_merah)
    indeks_fase_hijau = urutan_fase_hijau.index(fase_sekarang)
    one_hot_phase = np.zeros(4, dtype=np.float32)
    one_hot_phase[indeks_fase_hijau] = 1.0

    lama_fase_hijau = lb.trafficlight.getSpentDuration(lampu_merah)

    observation.extend(one_hot_phase)
    observation.append(lama_fase_hijau)

    observation = np.array(observation, dtype=np.float32)

    return observation

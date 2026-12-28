import libsumo as lb

jalur_masuk_lampu_merah = ["sundaiKeluar_0", "banuaAnyarKeluar_0", "suldamKeluar_0", "suldamKayuTangiKeluar_0"]
W_REF = 450.57
Q_REF = 12.99

def reward():
    accumulative_waiting_time = 0
    queue_length = 0

    for lane in jalur_masuk_lampu_merah:
        semua_kendaraan = lb.lane.getLastStepVehicleIDs(lane)
        for kendaraan in semua_kendaraan:
            kecepatan_setiap_kendaraan = lb.vehicle.getSpeed(kendaraan)
            if kecepatan_setiap_kendaraan < 0.1:
                accumulative_waiting_time += lb.vehicle.getAccumulatedWaitingTime(kendaraan)
                queue_length += 1

    return -((0.5 * accumulative_waiting_time / W_REF) +  (0.5 * queue_length /  Q_REF))


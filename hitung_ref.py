import libsumo as lb
from action import jalankan_action, urutan_fase_hijau
from reward import jalur_masuk_lampu_merah

semua_w, semua_q = [], []
step_asli = lb.simulationStep

def step_dan_catat():
    step_asli()
    berhenti = [v for lane in jalur_masuk_lampu_merah
                for v in lb.lane.getLastStepVehicleIDs(lane)
                if lb.vehicle.getSpeed(v) < 0.1]
    semua_w.append(sum(lb.vehicle.getAccumulatedWaitingTime(v) for v in berhenti))
    semua_q.append(len(berhenti))

lb.simulationStep = step_dan_catat

for seed in [1, 7, 16]:
    lb.start(["sumo", "-c", "mapSundai.sumocfg", "--seed", str(seed), "--waiting-time-memory", "3600"])
    fase = 0
    while lb.simulation.getTime() < 3600:
        fase_baru = (fase + 1) % 4
        jalankan_action(fase, fase_baru, 30)
        fase = fase_baru
    lb.close()

print("W_REF =", sum(semua_w) / len(semua_w))
print("Q_REF =", sum(semua_q) / len(semua_q))
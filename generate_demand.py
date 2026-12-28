import os
import sys
import random
from collections import Counter

if "SUMO_HOME" not in os.environ:
    raise EnvironmentError("SUMO_HOME belum diset.")

sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))

import sumolib

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
NETWORK_FILE = os.path.join(SCRIPT_DIR, "mapSundai.net.xml")
SIMULATION_TIME = 3600
BASE_SEED = 42
SMART_DEPARTURE = False

OUTPUT_FILE = os.path.join(SCRIPT_DIR, "mapSundaiDemand.rou.xml")

# Data ATCS Jembatan Sungai Andai (kend/jam)
ATCS_KE_SULTAN_ADAM = 208   # asumsi: masuk simpang lewat sundaiKeluar
ATCS_KE_SUNGAI_ANDAI = 412  # asumsi: keluar simpang lewat sundaiMasuk

# Tiga lengan lain TIDAK ada datanya. Diisi 412 supaya, dengan proporsi belok
# 25/50/25, total yang menuju sundaiMasuk = 412 (sesuai ATCS).
ARM_VOLUMES = {
    "sundaiKeluar": ATCS_KE_SULTAN_ADAM,
    "banuaAnyarKeluar": ATCS_KE_SUNGAI_ANDAI,
    "suldamKeluar": ATCS_KE_SUNGAI_ANDAI,
    "suldamKayuTangiKeluar": ATCS_KE_SUNGAI_ANDAI,
}

# Komposisi (motor, mobil, truk, bus) dalam persen
MIX_KE_SULTAN_ADAM = (78.7, 20.0, 1.3, 0.0)   # ATCS
MIX_KE_SUNGAI_ANDAI = (86.1, 13.2, 0.7, 0.0)  # ATCS
MIX_GABUNGAN = (83.3, 15.8, 0.9, 0.0)         # gabungan dua arah, untuk gerakan lain

# (kiri, lurus, kanan)
DESTINATIONS = {
    "sundaiKeluar": ("banuaAnyarMasuk", "suldamMasuk", "suldamKayuTangiMasuk"),
    "banuaAnyarKeluar": ("suldamMasuk", "suldamKayuTangiMasuk", "sundaiMasuk"),
    "suldamKeluar": ("suldamKayuTangiMasuk", "sundaiMasuk", "banuaAnyarMasuk"),
    "suldamKayuTangiKeluar": ("sundaiMasuk", "banuaAnyarMasuk", "suldamMasuk"),
}

TURN_RATIOS = (25, 50, 25)  # ASUMSI: kiri, lurus, kanan

def vtype(name, vclass, length, width, min_gap, accel, decel, max_speed, factor, dev):
    return {
        "vClass": vclass,
        "attrs": {
            "id": name, "vClass": vclass, "guiShape": vclass,
            "length": length, "width": width, "minGap": min_gap,
            "accel": accel, "decel": decel, "maxSpeed": max_speed,
            "speedFactor": factor, "speedDev": dev,
        },
    }


VEHICLE_TYPES = {
    "motor": vtype("motor", "motorcycle", "2.0", "0.7", "1.0", "3.0", "6.0", "30.56", "1.10", "0.20"),
    "mobil": vtype("mobil", "passenger", "4.5", "1.8", "2.5", "2.6", "4.5", "27.78", "1.00", "0.10"),
    "truk": vtype("truk", "truck", "8.0", "2.5", "2.5", "1.2", "4.0", "22.22", "0.90", "0.05"),
    "bus": vtype("bus", "bus", "12.0", "2.5", "2.5", "1.5", "4.0", "22.22", "0.95", "0.05"),
}


def split(total, ratios):
    """Bagi total sesuai rasio, jumlahnya selalu pas (largest remainder)."""
    exact = [total * r / sum(ratios) for r in ratios]
    result = [int(x) for x in exact]
    order = sorted(range(len(ratios)), key=lambda i: exact[i] - result[i], reverse=True)
    for i in order[:total - sum(result)]:
        result[i] += 1
    return result


def poisson_departure_times(total_vehicle, simulation_time):
    arrivals = []
    rate = total_vehicle / simulation_time
    current_time = 0.0
    while len(arrivals) < total_vehicle:
        current_time += random.expovariate(rate)
        if current_time > simulation_time:
            break
        arrivals.append(current_time)

    while len(arrivals) < total_vehicle:
        arrivals.append(random.uniform(0, simulation_time))

    return sorted(arrivals)


def check_network(net):
    for origin, destinations in DESTINATIONS.items():
        for destination in destinations:
            start, end = net.getEdge(origin), net.getEdge(destination)
            for spec in VEHICLE_TYPES.values():
                path, _ = net.getShortestPath(start, end, vClass=spec["vClass"])
                if path is None:
                    raise RuntimeError(f"Tidak ada rute {origin} -> {destination} untuk {spec['vClass']}")


def mix_for(origin, destination):
    if origin == "sundaiKeluar":
        return MIX_KE_SULTAN_ADAM
    if destination == "sundaiMasuk":
        return MIX_KE_SUNGAI_ANDAI
    return MIX_GABUNGAN


def generate_demand(output_file, seed):
    random.seed(seed)
    trips = []
    statistics = Counter()

    for origin, volume in ARM_VOLUMES.items():
        movements = []
        for destination, n in zip(DESTINATIONS[origin], split(volume, TURN_RATIOS)):
            types = []
            for name, count in zip(VEHICLE_TYPES, split(n, mix_for(origin, destination))):
                types += [name] * count
            movements += [(name, destination) for name in types]

        random.shuffle(movements)

        for depart, (name, destination) in zip(
                poisson_departure_times(volume, SIMULATION_TIME), movements):
            trips.append((depart, name, origin, destination))
            statistics[name] += 1

    trips.sort()
    depart_extra = 'departLane="best" departSpeed="max" ' if SMART_DEPARTURE else ""

    with open(output_file, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<routes>\n\n')
        for spec in VEHICLE_TYPES.values():
            attrs = " ".join(f'{k}="{v}"' for k, v in spec["attrs"].items())
            f.write(f"    <vType {attrs}/>\n")
        f.write("\n")

        for i, (depart, name, origin, destination) in enumerate(trips):
            f.write(
                f'    <trip id="{name}_{i}" type="{name}" depart="{depart:.2f}" '
                f'{depart_extra}departPosLat="random_free" '
                f'from="{origin}" to="{destination}"/>\n'
            )

        f.write("\n</routes>\n")

    return statistics, len(trips)


def main():
    check_network(sumolib.net.readNet(NETWORK_FILE))

    statistics, total = generate_demand(OUTPUT_FILE, BASE_SEED)
    print(f"{total} kendaraan -> {OUTPUT_FILE}")
    for name in VEHICLE_TYPES:
        print(f"    {name:8s}{statistics[name]:6d}")


if __name__ == "__main__":
    main()
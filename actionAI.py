import libsumo as lb
from gymnasium import spaces

LAMPU = "simpang4Sundai"
JALUR = ["sundaiKeluar_0", "banuaAnyarKeluar_0", "suldamKeluar_0", "suldamKayuTangiKeluar_0"]
FASE_HIJAU = [14, 2, 6, 10]
FASE_ALL_RED = 0
DETIK_KUNING = 3
DETIK_ALL_RED = 2
DURASI = [5, 10, 15, 20, 25, 30]
MAKS_MERAH = 120

def ruang_aksi(mode):
    return {
        "fase": spaces.Discrete(4),
        "fase_durasi": spaces.MultiDiscrete([4, len(DURASI)]),
        "durasi": spaces.Discrete(len(DURASI)),
    }[mode]

def pilih(aksi, mode, fase, terakhir_hijau):
    if mode == "durasi":
        return 0 if fase is None else (fase + 1) % 4, DURASI[int(aksi)]
    if mode == "fase":
        fase_baru, durasi = int(aksi), DURASI[0]
    else:
        fase_baru, durasi = int(aksi[0]), DURASI[int(aksi[1])]
    waktu = lb.simulation.getTime()
    telat = [i for i in range(4) if waktu - terakhir_hijau[i] > MAKS_MERAH and lb.lane.getLastStepHaltingNumber(JALUR[i]) > 0]
    if telat:
        fase_baru = min(telat, key=lambda i: terakhir_hijau[i])
    return fase_baru, durasi

def rencana(fase, fase_baru, durasi):
    transisi = []
    if fase is not None and fase != fase_baru:
        transisi = [FASE_HIJAU[fase] + 1] * DETIK_KUNING + [FASE_ALL_RED] * DETIK_ALL_RED
    return transisi + [FASE_HIJAU[fase_baru]] * durasi

def set_fase(indeks):
    lb.trafficlight.setPhase(LAMPU, indeks)
    lb.trafficlight.setPhaseDuration(LAMPU, 9999)
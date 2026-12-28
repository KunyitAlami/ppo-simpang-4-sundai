import libsumo as lb
from reward import reward

lampu_merah = "simpang4Sundai"
urutan_fase_hijau = [14, 2, 6, 10]
durasi_normal_lampu_hijau = 30
durasi = [5, 10, 15, 20, 25, 30]
detik_lampu_merah = 1
detik_lampu_kuning = 2

def action_fase_5_detik(chosen_action):
    # agen memilih action dari fase hijau yang ada
    # jalankan simulasi 5 detik dengan fase tersebut
    return chosen_action, 5

def action_fase_durasi(chosen_action, index_chosen_duration):
    # agen memilih action dari fase hijau yang ada
    # agen juga memilih durasi untuk fase tersebut sesuai dengan durasi yang ada
    # jalnkan simulasi dengan fase hijau dan durasi yang dipilih
    return chosen_action, durasi[index_chosen_duration]

def action_durasi_only(fase_hijau_sekarang, index_chosen_duration):
    # fase tidak berubah
    # agen hanya memilih durasi untuk fase yang sedang berlangsung
    # jadi alurnya, agen memilih durasi untuk fase -> jalankan simulasi sesuai durasi -> yellow-all red-yellow -> agen mmeilih durasi kembali seperti awal
    fase_hijau_berikutnya = (fase_hijau_sekarang+1)%4
    return fase_hijau_berikutnya, durasi[index_chosen_duration]

def jalankan(indeks_fase_hijau, durasi_detik):
    lb.trafficlight.setPhase(lampu_merah, indeks_fase_hijau)
    lb.trafficlight.setPhaseDuration(lampu_merah, durasi_detik)

    # setelah action dijalankan, hitung reward
    total_reward = 0
    for detik in range(durasi_detik):
        lb.simulationStep()
        total_reward += reward()

    return total_reward

# def jalankan_action(fase_hijau_sekarang, fase_hijau_baru, durasi):
#     # kalau fase yang dipilih sama dengan fase sebelumnya, tidak perlu yellow-all red-yellow
#     hijau_lama = urutan_fase_hijau[fase_hijau_sekarang]
#     hijau_baru = urutan_fase_hijau[fase_hijau_baru]

#     if hijau_lama == hijau_baru:
#         pass # tidak perlu fase yellow1-allred-yellow2
#     if hijau_lama != hijau_baru:
#         # jalankan yellow1-allred-yellow2
#         # yellow1 itu yellow punyanya hijau lama
#         # yellow2 itu yellow punyanya hijau baru
#         jalankan(hijau_lama + 1, detik_lampu_kuning)
#         jalankan(0, detik_lampu_merah)
#         jalankan(hijau_baru - 1, detik_lampu_kuning)

#     # kalau fasenya beda, baru pakai skema yellow-all red-yellow
#     jalankan(hijau_baru, durasi)


def jalankan_action(fase_hijau_sekarang, fase_hijau_baru, durasi):
    hijau_lama = urutan_fase_hijau[fase_hijau_sekarang]
    hijau_baru = urutan_fase_hijau[fase_hijau_baru]
    total_reward = 0

    if hijau_lama != hijau_baru:
        total_reward += jalankan(hijau_lama + 1, detik_lampu_kuning)
        total_reward += jalankan(0, detik_lampu_merah)
        total_reward += jalankan(hijau_baru - 1, detik_lampu_kuning)

    total_reward += jalankan(hijau_baru, durasi)
    return total_reward
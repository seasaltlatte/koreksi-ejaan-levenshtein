"""Membuat Gambar 1 (E1) dan Gambar 2 (E3) untuk artikel IJAI dari hasil/*.csv."""
import csv
import os
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = "hasil"
plt.rcParams.update({"font.size": 11, "font.family": "DejaVu Sans"})
WARNA = {"1": "#0072B2", "2": "#E69F00", "3": "#009E73"}  # palet ramah buta warna


def baca(n):
    with open(os.path.join(H, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))


# Gambar 1: E1
e1 = baca("e1.csv")
nama1 = {"A1_dnc": ("A1 Divide and Conquer", "1", "o"), "A2_memo": ("A2 Memoisasi", "2", "s"),
         "A3_tabel": ("A3 Tabel", "3", "^")}
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for kode, (label, w, mk) in nama1.items():
    r = [b for b in e1 if b["metode"] == kode]
    x = [int(b["panjang"]) for b in r]
    ax[0].plot(x, [float(b["waktu_detik"]) * 1000 for b in r], marker=mk, color=WARNA[w], label=label)
    ax[1].plot(x, [float(b["operasi"]) for b in r], marker=mk, color=WARNA[w], label=label + " (terukur)")
    ax[1].plot(x, [float(b["prediksi_operasi"]) for b in r], linestyle="--", color="black", linewidth=0.8)
ax[1].plot([], [], linestyle="--", color="black", linewidth=0.8, label="Prediksi teoretis")
for a, y, t in ((ax[0], "Waktu (ms)", "(a) Waktu eksekusi"), (ax[1], "Jumlah operasi", "(b) Jumlah operasi")):
    a.set_yscale("log"); a.set_xlabel("Panjang kata (m = n)"); a.set_ylabel(y); a.set_title(t, fontsize=11)
    a.grid(True, alpha=.3); a.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(H, "gambar1_e1.png"), dpi=300); plt.close(fig)

# Gambar 2: E3
e3 = baca("e3.csv")
nama2 = {"B1_brute_force": ("B1 Brute Force", "1", "o"), "B2_bnb": ("B2 Branch and Bound", "2", "s"),
         "B3_bfs": ("B3 BFS", "3", "^")}
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for i, d in enumerate(("1", "2")):
    for kode, (label, w, mk) in nama2.items():
        g = defaultdict(list)
        for b in e3:
            if b["jarak_min"] == d and b["metode"] == kode:
                g[int(b["m"])].append(float(b["waktu_detik"]) * 1000)
        xs = sorted(g)
        ax[i].plot(xs, [statistics.median(g[x]) for x in xs], marker=mk, color=WARNA[w], label=label)
    ax[i].set_yscale("log"); ax[i].set_xlabel("Panjang kata salah (m)")
    ax[i].set_title(f"({'ab'[i]}) Jarak minimum = {d}", fontsize=11); ax[i].grid(True, alpha=.3); ax[i].legend(fontsize=8)
ax[0].set_ylabel("Median waktu per kueri (ms)")
fig.tight_layout(); fig.savefig(os.path.join(H, "gambar2_e3.png"), dpi=300); plt.close(fig)
print("ok")

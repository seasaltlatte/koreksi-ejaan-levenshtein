"""Mengolah hasil/*.csv menjadi tabel ringkasan dan grafik untuk artikel.

    python analisis.py

Membutuhkan matplotlib (pip install matplotlib). Keluaran:
    hasil/ringkasan_e1.csv, hasil/ringkasan_e2.csv, hasil/ringkasan_e3.csv
    hasil/rq3_titik_potong.csv
    hasil/gambar_*.png
"""

import csv
import json
import os
import statistics
from collections import defaultdict

HASIL = "hasil"


def baca(nama):
    path = os.path.join(HASIL, nama)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tulis(nama, baris):
    if not baris:
        return
    kolom = list(dict.fromkeys(k for b in baris for k in b))
    with open(os.path.join(HASIL, nama), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kolom, restval="")
        w.writeheader()
        w.writerows(baris)
    print(f"  disimpan: {os.path.join(HASIL, nama)}")


def ringkas(baris, kunci, nilai="waktu_detik"):
    """Kelompokkan baris berdasarkan kunci, ambil median waktu per kelompok."""
    kelompok = defaultdict(list)
    for b in baris:
        kelompok[tuple(b[k] for k in kunci)].append(b)
    hasil = []
    for k, isi in sorted(kelompok.items(), key=lambda x: tuple(_angka(v) for v in x[0])):
        r = dict(zip(kunci, k))
        r["n_kueri"] = len(isi)
        r["median_waktu_ms"] = 1000 * statistics.median(float(b[nilai]) for b in isi)
        for kol in ("perhitungan_jarak", "sel_tabel", "string_dibangkitkan"):
            angka = [float(b[kol]) for b in isi if b.get(kol) not in ("", None)]
            if angka:
                r["median_" + kol] = statistics.median(angka)
        hasil.append(r)
    return hasil


def _angka(v):
    try:
        return (0, float(v))
    except ValueError:
        return (1, v)


def rq3(e2, konst):
    """Titik potong ukuran kamus D*: prediksi model vs hasil empiris.

    Empiris : T_B1 ~ a * D (regresi melalui titik nol), T_B3 = median (tidak bergantung D)
              D*_empiris = T_B3 / a
    Prediksi: D*_prediksi = c2 * (52m+26)^d * m / (c1 * m * n_rata) = c2 * (52m+26)^d / (c1 * n_rata)
    Dikelompokkan per (m, d), d = jarak minimum yang ditemukan.
    """
    c1, c2 = konst["c1"], konst["c2"]
    kel = defaultdict(lambda: {"b1": [], "b3": [], "n": []})
    for b in e2:
        d = b["jarak_min"]
        if d not in ("1", "2"):
            continue
        g = kel[(int(b["m"]), int(d))]
        if b["metode"] == "B1_brute_force":
            g["b1"].append((float(b["ukuran_kamus"]), float(b["waktu_detik"])))
            g["n"].append(float(b["rata_panjang_kamus"]))
        elif b["metode"] == "B3_bfs":
            g["b3"].append(float(b["waktu_detik"]))
    hasil = []
    for (m, d), g in sorted(kel.items()):
        if len(g["b1"]) < 3 or not g["b3"]:
            continue
        a = sum(D * t for D, t in g["b1"]) / sum(D * D for D, _ in g["b1"])
        t3 = statistics.median(g["b3"])
        n_rata = statistics.mean(g["n"])
        d_emp = t3 / a
        d_pred = c2 * (52 * m + 26) ** d / (c1 * n_rata)
        hasil.append({"m": m, "jarak_d": d, "n_kueri_b1": len(g["b1"]),
                      "D_bintang_empiris": round(d_emp), "D_bintang_prediksi": round(d_pred),
                      "rasio_prediksi_per_empiris": round(d_pred / d_emp, 3)})
    return hasil


def gambar(e1, e2, e3, rq3_baris):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  matplotlib belum terpasang: grafik dilewati (pip install matplotlib)")
        return

    if e1:
        fig, ax = plt.subplots(1, 2, figsize=(11, 4))
        for metode in ("A1_dnc", "A2_memo", "A3_tabel"):
            xs = [(int(b["panjang"]), float(b["waktu_detik"]) * 1000, float(b["operasi"]),
                   float(b["prediksi_operasi"])) for b in e1 if b["metode"] == metode]
            if not xs:
                continue
            ax[0].plot([x[0] for x in xs], [x[1] for x in xs], marker="o", label=metode)
            ax[1].plot([x[0] for x in xs], [x[2] for x in xs], marker="o", label=f"{metode} (terukur)")
            ax[1].plot([x[0] for x in xs], [x[3] for x in xs], linestyle="--", label=f"{metode} (teori)")
        for a, judul in ((ax[0], "Waktu (ms)"), (ax[1], "Jumlah operasi")):
            a.set_yscale("log"); a.set_xlabel("Panjang kata (m = n)"); a.set_ylabel(judul)
            a.grid(True, alpha=.3); a.legend(fontsize=7)
        fig.suptitle("E1: Divide and Conquer vs Program Dinamis")
        fig.tight_layout(); fig.savefig(os.path.join(HASIL, "gambar_e1.png"), dpi=200); plt.close(fig)

    if e2:
        fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
        for i, d in enumerate(("1", "2")):
            for metode in ("B1_brute_force", "B2_bnb", "B3_bfs"):
                rows = ringkas([b for b in e2 if b["jarak_min"] == d and b["metode"] == metode],
                               ["ukuran_kamus"])
                if rows:
                    ax[i].plot([float(r["ukuran_kamus"]) for r in rows],
                               [r["median_waktu_ms"] for r in rows], marker="o", label=metode)
            ax[i].set_title(f"jarak minimum = {d}"); ax[i].set_xlabel("Ukuran kamus (D)")
            ax[i].set_yscale("log"); ax[i].grid(True, alpha=.3); ax[i].legend(fontsize=7)
        ax[0].set_ylabel("Median waktu per kueri (ms)")
        fig.suptitle("E2: waktu terhadap ukuran kamus")
        fig.tight_layout(); fig.savefig(os.path.join(HASIL, "gambar_e2.png"), dpi=200); plt.close(fig)

    if e3:
        fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
        for i, d in enumerate(("1", "2")):
            for metode in ("B1_brute_force", "B2_bnb", "B3_bfs"):
                rows = ringkas([b for b in e3 if b["jarak_min"] == d and b["metode"] == metode], ["m"])
                if rows:
                    ax[i].plot([float(r["m"]) for r in rows], [r["median_waktu_ms"] for r in rows],
                               marker="o", label=metode)
            ax[i].set_title(f"jarak minimum = {d}"); ax[i].set_xlabel("Panjang kata salah (m)")
            ax[i].set_yscale("log"); ax[i].grid(True, alpha=.3); ax[i].legend(fontsize=7)
        ax[0].set_ylabel("Median waktu per kueri (ms)")
        fig.suptitle("E3: waktu terhadap panjang kata (kamus penuh)")
        fig.tight_layout(); fig.savefig(os.path.join(HASIL, "gambar_e3.png"), dpi=200); plt.close(fig)

    if rq3_baris:
        fig, ax = plt.subplots(figsize=(5.5, 5))
        for d, mk in (("1", "o"), ("2", "s")):
            rows = [r for r in rq3_baris if str(r["jarak_d"]) == d]
            ax.scatter([r["D_bintang_empiris"] for r in rows], [r["D_bintang_prediksi"] for r in rows],
                       marker=mk, label=f"jarak = {d}")
            for r in rows:
                ax.annotate(f"m={r['m']}", (r["D_bintang_empiris"], r["D_bintang_prediksi"]), fontsize=7)
        semua = [r["D_bintang_empiris"] for r in rq3_baris] + [r["D_bintang_prediksi"] for r in rq3_baris]
        lo, hi = max(min(semua) / 2, 1), max(semua) * 2
        ax.plot([lo, hi], [lo, hi], "k--", linewidth=.8, label="prediksi = empiris")
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlabel("D* empiris"); ax.set_ylabel("D* prediksi model")
        ax.grid(True, alpha=.3); ax.legend(fontsize=8); ax.set_title("RQ3: titik potong B1 vs B3")
        fig.tight_layout(); fig.savefig(os.path.join(HASIL, "gambar_rq3.png"), dpi=200); plt.close(fig)
    print("  grafik disimpan di folder hasil/")


def main():
    e1, e2, e3 = baca("e1.csv"), baca("e2.csv"), baca("e3.csv")
    tulis("ringkasan_e1.csv", e1)
    tulis("ringkasan_e2.csv", ringkas(e2, ["jarak_min", "ukuran_kamus", "metode"]))
    tulis("ringkasan_e3.csv", ringkas(e3, ["jarak_min", "m", "metode"]))
    rq3_baris = []
    path_k = os.path.join(HASIL, "konstanta.json")
    if e2 and os.path.exists(path_k):
        with open(path_k, encoding="utf-8") as f:
            rq3_baris = rq3(e2, json.load(f))
        tulis("rq3_titik_potong.csv", rq3_baris)
        for r in rq3_baris:
            print(f"  m={r['m']:2d} d={r['jarak_d']}  D* empiris={r['D_bintang_empiris']:>10}  "
                  f"prediksi={r['D_bintang_prediksi']:>10}  rasio={r['rasio_prediksi_per_empiris']}")
    gambar(e1, e2, e3, rq3_baris)


if __name__ == "__main__":
    main()

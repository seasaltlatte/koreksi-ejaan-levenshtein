"""Menjalankan eksperimen E1-E3 dan kalibrasi RQ3. Hasil disimpan di folder hasil/.

Contoh:
    python eksperimen.py --kamus data/kata-dasar.txt            # lengkap
    python eksperimen.py --kamus data/kata-dasar.txt --cepat    # uji coba singkat

E1 (RQ1)  waktu A1/A2/A3 terhadap panjang kata          -> hasil/e1.csv
E2 (RQ2)  waktu B1/B2/B3 terhadap ukuran kamus          -> hasil/e2.csv
E3 (RQ2)  waktu B1/B2/B3 terhadap panjang kata dan k    -> hasil/e3.csv
Kalibrasi (RQ3) konstanta c1 dan c2 dari data terpisah  -> hasil/konstanta.json
Spesifikasi mesin                                       -> hasil/mesin.json
"""

import argparse
import csv
import gc
import json
import os
import platform
import random
import statistics
import time
from string import ascii_lowercase

from src.cari import cari_bfs, cari_bnb, cari_brute_force, kelompokkan_per_panjang
from src.data import buat_data_uji, muat_kamus
from src.jarak import Pencacah, jumlah_panggilan_dnc, lev_dnc, lev_memo, lev_tabel

HASIL = "hasil"


def ukur(fungsi, ulang):
    """Median waktu (detik) dari beberapa kali pengulangan, setelah satu kali pemanasan."""
    fungsi()
    waktu = []
    gc_aktif = gc.isenabled()
    gc.disable()
    try:
        for _ in range(ulang):
            t0 = time.perf_counter()
            fungsi()
            waktu.append(time.perf_counter() - t0)
    finally:
        if gc_aktif:
            gc.enable()
    return statistics.median(waktu)


def tulis_csv(nama, baris):
    if not baris:
        return
    path = os.path.join(HASIL, nama)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0].keys()))
        w.writeheader()
        w.writerows(baris)
    print(f"  disimpan: {path} ({len(baris)} baris)")


# --------------------------------------------------------------------------
def e1(args):
    print("E1: Lapisan 1, waktu terhadap panjang kata")
    rng = random.Random(42)
    baris = []
    for L in args.e1_panjang:
        s = "".join(rng.choice(ascii_lowercase) for _ in range(L))
        t = "".join(rng.choice(ascii_lowercase) for _ in range(L))
        prediksi_a1 = jumlah_panggilan_dnc(L, L)
        for nama, f in (("A1_dnc", lev_dnc), ("A2_memo", lev_memo), ("A3_tabel", lev_tabel)):
            if nama == "A1_dnc" and prediksi_a1 > args.a1_batas_panggilan:
                continue  # terlalu lama; dicatat sebagai tidak dijalankan
            p = Pencacah()
            jarak = f(s, t, p)
            ulang = 1 if (nama == "A1_dnc" and prediksi_a1 > 10**6) else args.ulang
            dt = ukur(lambda: f(s, t), ulang)
            baris.append({"panjang": L, "metode": nama, "jarak": jarak, "waktu_detik": dt,
                          "operasi": p.n,
                          "prediksi_operasi": prediksi_a1 if nama == "A1_dnc" else (L + 1) ** 2 if nama == "A2_memo" else L * L})
            print(f"  L={L:3d} {nama:9s} {dt:.6f} s  operasi={p.n}")
    tulis_csv("e1.csv", baris)


# --------------------------------------------------------------------------
def jalankan_tiga(kata, kamus, per_panjang, kamus_set, ulang):
    b1 = cari_brute_force(kata, kamus)
    b2 = cari_bnb(kata, per_panjang)
    b3 = cari_bfs(kata, kamus_set, kedalaman_maks=2)
    if (b2.jarak, b2.kandidat) != (b1.jarak, b1.kandidat):
        raise AssertionError(f"B2 berbeda dari B1 untuk {kata!r}")
    if b1.jarak <= 2 and (b3.jarak, b3.kandidat) != (b1.jarak, b1.kandidat):
        raise AssertionError(f"B3 berbeda dari B1 untuk {kata!r}")
    hasil = []
    for nama, f, r in (("B1_brute_force", lambda: cari_brute_force(kata, kamus), b1),
                       ("B2_bnb", lambda: cari_bnb(kata, per_panjang), b2),
                       ("B3_bfs", lambda: cari_bfs(kata, kamus_set, 2), b3)):
        hasil.append((nama, ukur(f, ulang), r))
    return b1.jarak, hasil


def baris_hasil(dasar, nama, dt, r):
    st = r.statistik
    return {**dasar, "metode": nama, "waktu_detik": dt,
            "perhitungan_jarak": st.get("perhitungan_jarak", ""),
            "sel_tabel": st.get("sel_tabel", ""),
            "string_dibangkitkan": st.get("string_dibangkitkan", ""),
            "jumlah_kandidat": len(r.kandidat)}


def subset_kamus(kamus, D, wajib, rng):
    wajib = list(dict.fromkeys(wajib))
    wajib_set = set(wajib)
    sisa = [w for w in kamus if w not in wajib_set]
    return sorted(wajib + rng.sample(sisa, max(0, min(D, len(kamus)) - len(wajib))))


def e2(args, kamus):
    print("E2: Lapisan 2, waktu terhadap ukuran kamus")
    uji = buat_data_uji(kamus, args.e2_panjang, [1, 2], args.e2_per_sel, seed=42)
    rng = random.Random(42)
    baris = []
    for D in args.e2_ukuran:
        sub = kamus if D >= len(kamus) else subset_kamus(kamus, D, [u["asli"] for u in uji], rng)
        per_panjang, kamus_set = kelompokkan_per_panjang(sub), set(sub)
        rata_n = statistics.mean(len(w) for w in sub)
        for u in uji:
            jarak, hasil = jalankan_tiga(u["salah"], sub, per_panjang, kamus_set, args.ulang)
            dasar = {"ukuran_kamus": len(sub), "rata_panjang_kamus": round(rata_n, 3),
                     "kata_salah": u["salah"], "kata_asli": u["asli"], "m": len(u["salah"]),
                     "k": u["k"], "jarak_min": jarak}
            baris += [baris_hasil(dasar, *h) for h in hasil]
        print(f"  D={len(sub):6d} selesai ({len(uji)} kueri)")
    tulis_csv("e2.csv", baris)


def e3(args, kamus):
    print("E3: Lapisan 2, waktu terhadap panjang kata dan jumlah kesalahan")
    uji = buat_data_uji(kamus, args.e3_panjang, [1, 2], args.e3_per_sel, seed=43)
    per_panjang, kamus_set = kelompokkan_per_panjang(kamus), set(kamus)
    rata_n = statistics.mean(len(w) for w in kamus)
    baris = []
    for u in uji:
        jarak, hasil = jalankan_tiga(u["salah"], kamus, per_panjang, kamus_set, args.ulang)
        dasar = {"ukuran_kamus": len(kamus), "rata_panjang_kamus": round(rata_n, 3),
                 "kata_salah": u["salah"], "kata_asli": u["asli"], "m": len(u["salah"]),
                 "k": u["k"], "jarak_min": jarak}
        baris += [baris_hasil(dasar, *h) for h in hasil]
    print(f"  {len(uji)} kueri selesai")
    tulis_csv("e3.csv", baris)


# --------------------------------------------------------------------------
def kalibrasi(args, kamus):
    """Konstanta model biaya, diukur pada data terpisah (seed berbeda, kamus kecil).

    T_B1 ~ c1 * D * m * n_rata         ->  c1 = T_B1 / (D * m * n_rata)
    T_B3 ~ c2 * (52m + 26)^d * m       ->  c2 = T_B3 / ((52m + 26)^d * m)
    d = jarak minimum yang ditemukan (kedalaman BFS yang benar-benar dijalankan).
    """
    print("Kalibrasi RQ3")
    rng = random.Random(99)
    D = min(args.kalibrasi_ukuran, len(kamus))
    uji = buat_data_uji(kamus, args.e2_panjang, [1, 2], 5, seed=99)
    sub = subset_kamus(kamus, D, [u["asli"] for u in uji], rng)
    per_panjang, kamus_set = kelompokkan_per_panjang(sub), set(sub)
    rata_n = statistics.mean(len(w) for w in sub)
    c1, c2 = [], []
    for u in uji:
        kata, m = u["salah"], len(u["salah"])
        b3 = cari_bfs(kata, kamus_set, 2)
        if b3.jarak is None or b3.jarak == 0:
            continue
        t1 = ukur(lambda: cari_brute_force(kata, sub), args.ulang)
        t3 = ukur(lambda: cari_bfs(kata, kamus_set, 2), args.ulang)
        c1.append(t1 / (len(sub) * m * rata_n))
        c2.append(t3 / ((52 * m + 26) ** b3.jarak * m))
    konst = {"c1": statistics.median(c1), "c2": statistics.median(c2),
             "ukuran_kamus_kalibrasi": len(sub), "jumlah_kueri": len(c1),
             "rata_panjang_kamus_penuh": statistics.mean(len(w) for w in kamus)}
    with open(os.path.join(HASIL, "konstanta.json"), "w", encoding="utf-8") as f:
        json.dump(konst, f, indent=2)
    print(f"  c1={konst['c1']:.3e}  c2={konst['c2']:.3e}")


def catat_mesin():
    info = {"python": platform.python_version(), "implementasi": platform.python_implementation(),
            "os": platform.platform(), "prosesor": platform.processor(),
            "waktu_mulai": time.strftime("%Y-%m-%d %H:%M:%S")}
    with open(os.path.join(HASIL, "mesin.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kamus", default="data/kata-dasar.txt")
    ap.add_argument("--cepat", action="store_true", help="uji coba singkat dengan parameter kecil")
    ap.add_argument("--hanya", nargs="*", choices=["e1", "e2", "e3", "kalibrasi"])
    ap.add_argument("--e3-per-sel", type=int, default=None,
                    help="jumlah kueri per (panjang kata, k) untuk E3 (bawaan: 8)")
    args = ap.parse_args()
    e3_per_sel_cli = args.e3_per_sel

    if args.cepat:
        args.ulang, args.a1_batas_panggilan = 3, 2 * 10**5
        args.e1_panjang = [1, 2, 3, 4, 5, 6, 8, 10, 15, 20]
        args.e2_ukuran, args.e2_panjang, args.e2_per_sel = [500, 1000, 2000], [5, 7], 2
        args.e3_panjang, args.e3_per_sel = [4, 6, 8], 2
        args.kalibrasi_ukuran = 500
    else:
        args.ulang, args.a1_batas_panggilan = 5, 3 * 10**6
        args.e1_panjang = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20, 25, 30]
        args.e2_ukuran = [1000, 2500, 5000, 10000, 20000, 10**9]  # 10**9 = seluruh kamus
        args.e2_panjang, args.e2_per_sel = [4, 6, 8], 5
        args.e3_panjang, args.e3_per_sel = [3, 4, 5, 6, 7, 8, 9, 10, 12], 8
        args.kalibrasi_ukuran = 2000
    if e3_per_sel_cli is not None:
        args.e3_per_sel = e3_per_sel_cli

    os.makedirs(HASIL, exist_ok=True)
    catat_mesin()
    langkah = args.hanya or ["e1", "e2", "e3", "kalibrasi"]
    if "e1" in langkah:
        e1(args)
    if any(x in langkah for x in ("e2", "e3", "kalibrasi")):
        kamus = muat_kamus(args.kamus)
        print(f"Kamus: {len(kamus)} kata dari {args.kamus}")
        if "e2" in langkah:
            e2(args, kamus)
        if "e3" in langkah:
            e3(args, kamus)
        if "kalibrasi" in langkah:
            kalibrasi(args, kamus)


if __name__ == "__main__":
    main()

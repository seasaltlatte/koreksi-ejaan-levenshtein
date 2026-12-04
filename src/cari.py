"""Lapisan 2: mencari kandidat koreksi di kamus.

B1  cari_brute_force   memindai seluruh kamus
B2  cari_bnb           Branch and Bound dengan batas bawah |len(w) - m|
B3  cari_bfs           BFS pada ruang status string (simpul = string, sisi = 1 edit)

Ketiga fungsi mengembalikan objek `Hasil` dengan:
    jarak      jarak minimum yang ditemukan
    kandidat   semua kata kamus dengan jarak minimum tersebut (terurut alfabet)
    statistik  jumlah operasi (perhitungan jarak, sel tabel, string dibangkitkan)
"""

from dataclasses import dataclass, field
from string import ascii_lowercase

from .jarak import Pencacah, lev_tabel

ALFABET = ascii_lowercase  # kamus sudah dibersihkan menjadi huruf a-z saja


@dataclass
class Hasil:
    jarak: int
    kandidat: list
    statistik: dict = field(default_factory=dict)


# --------------------------------------------------------------------------
# B1  Brute Force
# --------------------------------------------------------------------------
def cari_brute_force(kata, kamus):
    """Hitung jarak ke setiap kata di kamus: O(D * m * n)."""
    sel = Pencacah()
    terbaik, kandidat = None, []
    for w in kamus:
        d = lev_tabel(kata, w, sel)
        if terbaik is None or d < terbaik:
            terbaik, kandidat = d, [w]
        elif d == terbaik:
            kandidat.append(w)
    return Hasil(terbaik, sorted(kandidat),
                 {"perhitungan_jarak": len(kamus), "sel_tabel": sel.n})


# --------------------------------------------------------------------------
# B2  Branch and Bound
# --------------------------------------------------------------------------
def kelompokkan_per_panjang(kamus):
    """Persiapan B2 (dilakukan sekali): kamus dikelompokkan berdasarkan panjang kata."""
    kelompok = {}
    for w in kamus:
        kelompok.setdefault(len(w), []).append(w)
    return kelompok


def cari_bnb(kata, kamus_per_panjang, cutoff=True):
    """Least cost search dengan taksiran biaya c(w) = |len(w) - m|.

    c(w) adalah batas bawah jarak sebenarnya, karena untuk menyamakan panjang
    dibutuhkan paling sedikit |len(w) - m| operasi sisip atau hapus.
    Kelompok kata diproses dari c terkecil. Pencarian berhenti jika
    c > jarak terbaik (bukan >=, supaya kandidat seri tidak terlewat).
    cutoff=True: perhitungan satu kata juga dihentikan lebih awal jika nilai
    minimum baris tabel sudah melebihi jarak terbaik.
    """
    m = len(kata)
    urutan = sorted(kamus_per_panjang, key=lambda L: (abs(L - m), L))
    sel = Pencacah()
    terbaik, kandidat = None, []
    dihitung, kelompok_dibuka = 0, 0
    for L in urutan:
        batas = abs(L - m)
        if terbaik is not None and batas > terbaik:
            break  # pangkas: semua kelompok sisanya punya batas bawah > terbaik
        kelompok_dibuka += 1
        for w in kamus_per_panjang[L]:
            dihitung += 1
            maks = terbaik if (cutoff and terbaik is not None) else None
            d = lev_tabel(kata, w, sel, maks=maks)
            if terbaik is None or d < terbaik:
                terbaik, kandidat = d, [w]
            elif d == terbaik:
                kandidat.append(w)
    return Hasil(terbaik, sorted(kandidat),
                 {"perhitungan_jarak": dihitung, "sel_tabel": sel.n,
                  "kelompok_dibuka": kelompok_dibuka})


# --------------------------------------------------------------------------
# B3  BFS pada ruang status
# --------------------------------------------------------------------------
def tetangga(s):
    """Semua string berjarak satu edit dari s (sebelum duplikat dibuang).

    hapus: m, ganti: 25m, sisip: 26(m+1)  ->  total 52m + 26 string.
    """
    m = len(s)
    for i in range(m):
        yield s[:i] + s[i + 1:]                       # hapus
    for i in range(m):
        for c in ALFABET:
            if c != s[i]:
                yield s[:i] + c + s[i + 1:]           # ganti
    for i in range(m + 1):
        for c in ALFABET:
            yield s[:i] + c + s[i:]                   # sisip


def cari_bfs(kata, kamus_set, kedalaman_maks=2):
    """BFS lapis demi lapis. Lapisan d berisi semua string berjarak tepat d.

    Lapisan pertama yang memuat kata kamus memberikan jarak minimum.
    Jika sampai kedalaman_maks tidak ada kata kamus, jarak = None.
    """
    if kata in kamus_set:
        return Hasil(0, [kata], {"string_dibangkitkan": 0, "string_unik": 1})
    dikunjungi = {kata}
    lapisan = [kata]
    dibangkitkan = 0
    for d in range(1, kedalaman_maks + 1):
        berikut = []
        for s in lapisan:
            for u in tetangga(s):
                dibangkitkan += 1
                if u not in dikunjungi:
                    dikunjungi.add(u)
                    berikut.append(u)
        ketemu = sorted(u for u in berikut if u in kamus_set)
        if ketemu:
            return Hasil(d, ketemu, {"string_dibangkitkan": dibangkitkan,
                                     "string_unik": len(dikunjungi)})
        lapisan = berikut
    return Hasil(None, [], {"string_dibangkitkan": dibangkitkan,
                            "string_unik": len(dikunjungi)})

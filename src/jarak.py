"""Lapisan 1: menghitung Levenshtein distance antara dua kata.

A1  lev_dnc    Divide and Conquer (rekursif murni, tanpa penyimpanan)
A2  lev_memo   Program Dinamis, rekursif + memoisasi
A3  lev_tabel  Program Dinamis, tabel (m+1) x (n+1) diisi dari D(0,0)

Relasi rekurens yang sama dipakai ketiganya:
    D(i,0) = i,  D(0,j) = j
    D(i,j) = min( D(i-1,j) + 1,               # hapus
                  D(i,j-1) + 1,               # sisip
                  D(i-1,j-1) + [s_i != t_j] ) # ganti / cocok

Setiap fungsi menerima objek `Pencacah` opsional untuk menghitung jumlah
operasi dasar (pemanggilan fungsi atau sel tabel). Angka ini dipakai untuk
membandingkan hasil empiris dengan analisis kompleksitas teoretis.
"""

import sys
from functools import lru_cache


class Pencacah:
    """Penghitung operasi dasar sederhana."""

    def __init__(self):
        self.n = 0

    def tambah(self, k=1):
        self.n += k


# --------------------------------------------------------------------------
# A1  Divide and Conquer
# --------------------------------------------------------------------------
def lev_dnc(s, t, pencacah=None):
    """Rekursif murni. Upa-masalah yang sama dihitung berulang kali.

    Jumlah pemanggilan C(i,j) = 1 + C(i-1,j) + C(i,j-1) + C(i-1,j-1),
    dengan C(i,0) = C(0,j) = 1. Lihat `jumlah_panggilan_dnc`.
    """

    def d(i, j):
        if pencacah is not None:
            pencacah.tambah()
        if i == 0:
            return j
        if j == 0:
            return i
        biaya = 0 if s[i - 1] == t[j - 1] else 1
        return min(d(i - 1, j) + 1,
                   d(i, j - 1) + 1,
                   d(i - 1, j - 1) + biaya)

    return d(len(s), len(t))


def jumlah_panggilan_dnc(m, n):
    """Jumlah pemanggilan fungsi A1 yang diprediksi secara teoretis."""
    C = [[1] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            C[i][j] = 1 + C[i - 1][j] + C[i][j - 1] + C[i - 1][j - 1]
    return C[m][n]


# --------------------------------------------------------------------------
# A2  Program Dinamis: rekursif + memoisasi
# --------------------------------------------------------------------------
def lev_memo(s, t, pencacah=None):
    """Rekursi yang sama dengan A1, tetapi setiap D(i,j) hanya dihitung sekali."""
    batas_lama = sys.getrecursionlimit()
    sys.setrecursionlimit(max(batas_lama, 4 * (len(s) + len(t)) + 100))

    @lru_cache(maxsize=None)
    def d(i, j):
        if pencacah is not None:
            pencacah.tambah()  # dihitung hanya saat benar-benar dihitung (bukan cache)
        if i == 0:
            return j
        if j == 0:
            return i
        biaya = 0 if s[i - 1] == t[j - 1] else 1
        return min(d(i - 1, j) + 1,
                   d(i, j - 1) + 1,
                   d(i - 1, j - 1) + biaya)

    try:
        return d(len(s), len(t))
    finally:
        sys.setrecursionlimit(batas_lama)


# --------------------------------------------------------------------------
# A3  Program Dinamis: tabel
# --------------------------------------------------------------------------
def lev_tabel(s, t, pencacah=None, maks=None):
    """Mengisi tabel baris demi baris. Hanya dua baris yang disimpan: memori O(n).

    maks (opsional): jika nilai minimum suatu baris sudah > maks, jarak akhir
    pasti > maks, sehingga perhitungan dihentikan dan dikembalikan maks + 1.
    Nilai minimum baris tidak pernah turun dari baris ke baris, sehingga
    pemotongan ini aman. Dipakai sebagai cut-off pada Branch and Bound.
    """
    m, n = len(s), len(t)
    sebelum = list(range(n + 1))
    for i in range(1, m + 1):
        sekarang = [i] + [0] * n
        si = s[i - 1]
        for j in range(1, n + 1):
            biaya = 0 if si == t[j - 1] else 1
            sekarang[j] = min(sebelum[j] + 1,
                              sekarang[j - 1] + 1,
                              sebelum[j - 1] + biaya)
        if pencacah is not None:
            pencacah.tambah(n)
        if maks is not None and min(sekarang) > maks:
            return maks + 1
        sebelum = sekarang
    return sebelum[n]

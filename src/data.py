"""Memuat dan membersihkan kamus, serta membangkitkan data uji salah ketik."""

import random
import re
from string import ascii_lowercase

POLA_BERSIH = re.compile(r"^[a-z]+$")


def muat_kamus(path):
    """Baca satu kata per baris, huruf kecil, hanya a-z, tanpa duplikat, terurut."""
    with open(path, encoding="utf-8") as f:
        kata = {baris.strip().lower() for baris in f}
    return sorted(w for w in kata if POLA_BERSIH.match(w))


def salah_ketik(kata, k, rng):
    """Beri k operasi edit acak (hapus/ganti/sisip) pada kata."""
    s = kata
    for _ in range(k):
        op = rng.choice(("hapus", "ganti", "sisip")) if len(s) > 1 else "sisip"
        if op == "hapus":
            i = rng.randrange(len(s))
            s = s[:i] + s[i + 1:]
        elif op == "ganti":
            i = rng.randrange(len(s))
            c = rng.choice([c for c in ascii_lowercase if c != s[i]])
            s = s[:i] + c + s[i + 1:]
        else:
            i = rng.randrange(len(s) + 1)
            s = s[:i] + rng.choice(ascii_lowercase) + s[i:]
    return s


def buat_data_uji(kamus, panjang_list, k_list, per_sel, seed=42):
    """Data uji bertingkat per (panjang kata asli, jumlah kesalahan k).

    Salah ketik yang kebetulan ada di kamus dibuang, karena kata itu tidak salah.
    Mengembalikan list of dict: asli, salah, k, panjang.
    """
    rng = random.Random(seed)
    kamus_set = set(kamus)
    per_panjang = {}
    for w in kamus:
        per_panjang.setdefault(len(w), []).append(w)
    data = []
    for L in panjang_list:
        sumber = per_panjang.get(L, [])
        if not sumber:
            continue
        for k in k_list:
            didapat, percobaan = 0, 0
            while didapat < per_sel and percobaan < per_sel * 50:
                percobaan += 1
                asli = rng.choice(sumber)
                salah = salah_ketik(asli, k, rng)
                if salah in kamus_set or salah == asli:
                    continue
                data.append({"asli": asli, "salah": salah, "k": k, "panjang": L})
                didapat += 1
    return data

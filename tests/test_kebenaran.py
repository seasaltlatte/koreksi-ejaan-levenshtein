"""Uji kebenaran: semua pendekatan harus memberi hasil identik.

Jalankan dari folder koreksi-ejaan:
    python -m unittest discover -s tests -v
"""

import os
import random
import sys
import unittest
from string import ascii_lowercase

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.jarak import (Pencacah, jumlah_panggilan_dnc, lev_dnc, lev_memo,  # noqa: E402
                       lev_tabel)
from src.cari import (cari_bfs, cari_bnb, cari_brute_force,  # noqa: E402
                      kelompokkan_per_panjang, tetangga)
from src.data import buat_data_uji, salah_ketik  # noqa: E402

KAMUS_KECIL = sorted({
    "makan", "ikan", "minum", "mata", "makna", "malam", "sekolah", "sekolahan",
    "rumah", "ramah", "kamus", "kursi", "meja", "buku", "baca", "bacaan", "jalan",
    "jalur", "kota", "kata", "kita", "pita", "batu", "bata", "batik", "makam",
    "pakan", "lekas", "kelas", "keras", "beras", "teras", "bebas", "lemas",
})


def acak(rng, panjang):
    return "".join(rng.choice("abcde") for _ in range(panjang))


class TestJarak(unittest.TestCase):
    def test_contoh_dikenal(self):
        kasus = [("mkan", "makan", 1), ("kitten", "sitting", 3), ("", "abc", 3),
                 ("abc", "", 3), ("sama", "sama", 0), ("flaw", "lawn", 2)]
        for s, t, d in kasus:
            with self.subTest(s=s, t=t):
                self.assertEqual(lev_dnc(s, t), d)
                self.assertEqual(lev_memo(s, t), d)
                self.assertEqual(lev_tabel(s, t), d)

    def test_tiga_pendekatan_identik(self):
        rng = random.Random(1)
        for _ in range(300):
            s, t = acak(rng, rng.randint(0, 6)), acak(rng, rng.randint(0, 6))
            with self.subTest(s=s, t=t):
                d = lev_tabel(s, t)
                self.assertEqual(lev_memo(s, t), d)
                self.assertEqual(lev_dnc(s, t), d)

    def test_jumlah_panggilan_dnc_sesuai_rumus(self):
        for m in range(0, 6):
            for n in range(0, 6):
                p = Pencacah()
                lev_dnc("a" * m, "b" * n, p)
                self.assertEqual(p.n, jumlah_panggilan_dnc(m, n))

    def test_memo_menghitung_tiap_sel_sekali(self):
        p = Pencacah()
        lev_memo("abcdef", "azced", p)
        self.assertEqual(p.n, (6 + 1) * (5 + 1))

    def test_cutoff_aman(self):
        rng = random.Random(2)
        for _ in range(300):
            s, t = acak(rng, rng.randint(0, 8)), acak(rng, rng.randint(0, 8))
            d = lev_tabel(s, t)
            for maks in range(0, 6):
                hasil = lev_tabel(s, t, maks=maks)
                if d <= maks:
                    self.assertEqual(hasil, d)
                else:
                    self.assertGreater(hasil, maks)


class TestPencarian(unittest.TestCase):
    def test_jumlah_tetangga_52m_26(self):
        for kata in ["a", "ab", "makan", "sekolah"]:
            self.assertEqual(sum(1 for _ in tetangga(kata)), 52 * len(kata) + 26)

    def test_tetangga_berjarak_satu(self):
        for u in tetangga("kata"):
            self.assertEqual(lev_tabel("kata", u), 1)

    def test_tiga_strategi_identik(self):
        rng = random.Random(3)
        per_panjang = kelompokkan_per_panjang(KAMUS_KECIL)
        kamus_set = set(KAMUS_KECIL)
        for _ in range(400):
            asli = rng.choice(KAMUS_KECIL)
            salah = salah_ketik(asli, rng.choice((1, 2)), rng)
            with self.subTest(salah=salah):
                b1 = cari_brute_force(salah, KAMUS_KECIL)
                b2 = cari_bnb(salah, per_panjang, cutoff=True)
                b2n = cari_bnb(salah, per_panjang, cutoff=False)
                self.assertEqual((b2.jarak, b2.kandidat), (b1.jarak, b1.kandidat))
                self.assertEqual((b2n.jarak, b2n.kandidat), (b1.jarak, b1.kandidat))
                self.assertLessEqual(b2.statistik["perhitungan_jarak"], len(KAMUS_KECIL))
                b3 = cari_bfs(salah, kamus_set, kedalaman_maks=2)
                if b1.jarak <= 2:
                    self.assertEqual((b3.jarak, b3.kandidat), (b1.jarak, b1.kandidat))
                else:
                    self.assertIsNone(b3.jarak)

    def test_contoh_mkan(self):
        b1 = cari_brute_force("mkan", KAMUS_KECIL)
        self.assertEqual(b1.jarak, 1)
        self.assertIn("makan", b1.kandidat)


class TestData(unittest.TestCase):
    def test_salah_ketik_tidak_ada_di_kamus_dan_berjarak_paling_banyak_k(self):
        data = buat_data_uji(KAMUS_KECIL, [4, 5], [1, 2], per_sel=10, seed=7)
        kamus_set = set(KAMUS_KECIL)
        self.assertTrue(data)
        for baris in data:
            self.assertNotIn(baris["salah"], kamus_set)
            self.assertLessEqual(lev_tabel(baris["asli"], baris["salah"]), baris["k"])
            self.assertTrue(set(baris["salah"]) <= set(ascii_lowercase))


if __name__ == "__main__":
    unittest.main()

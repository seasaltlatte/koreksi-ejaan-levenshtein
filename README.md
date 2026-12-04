# Koreksi Ejaan Kata Dasar Bahasa Indonesia: Analisis Kompleksitas Algoritma

Source code final project Desain Analisis Algoritma. Proyek ini membandingkan:

| Kode | Algoritma | Materi | Fungsi |
|---|---|---|---|
| A1 | Rekursif murni | Divide and Conquer | `src/jarak.py: lev_dnc` |
| A2 | Rekursif + memoisasi | Program Dinamis | `src/jarak.py: lev_memo` |
| A3 | Tabel | Program Dinamis | `src/jarak.py: lev_tabel` |
| B1 | Pindai seluruh kamus | Brute Force | `src/cari.py: cari_brute_force` |
| B2 | Least cost search, batas bawah \|len(w) − m\| | Branch and Bound | `src/cari.py: cari_bnb` |
| B3 | Ruang status string, lapis demi lapis | BFS | `src/cari.py: cari_bfs` |

## Persiapan

1. Python 3.10 atau lebih baru.
2. `pip install -r requirements.txt` (hanya matplotlib, untuk grafik).
3. Taruh kamus di `data/kata-dasar.txt`, satu kata per baris. Kamus yang dipakai: `data/kata-dasar.txt` dari repositori [Sastrawi](https://github.com/sastrawi/sastrawi). Kamus ini berasal dari Kateglo dengan lisensi CC-BY-NC-SA 3.0, jadi sumbernya wajib disebut di artikel.

## Menjalankan

```bash
python -m unittest discover -s tests -v                       # uji kebenaran (wajib lolos dulu)
python eksperimen.py --kamus data/kata-dasar.txt --cepat      # uji coba singkat (beberapa detik)
python eksperimen.py --kamus data/kata-dasar.txt              # eksperimen lengkap
python analisis.py                                            # tabel ringkasan + grafik eksplorasi
python gambar_artikel.py                                      # grafik final 300 DPI untuk artikel
```

Semua keluaran tersimpan di `hasil/`:

| File | Isi |
|---|---|
| `e1.csv`, `ringkasan_e1.csv`, `gambar_e1.png` | Skenario E1: A1–A3 terhadap panjang kata |
| `e2.csv`, `ringkasan_e2.csv`, `gambar_e2.png` | Skenario E2: B1–B3 terhadap ukuran kamus |
| `e3.csv`, `ringkasan_e3.csv`, `gambar_e3.png` | Skenario E3: B1–B3 terhadap panjang kata |
| `gambar1_e1.png`, `gambar2_e3.png` | Grafik final untuk artikel (dihasilkan `gambar_artikel.py`) |
| `mesin.json` | Spesifikasi mesin tempat eksperimen dijalankan |

Untuk menjalankan sebagian saja: `python eksperimen.py --hanya e1` (pilihan: `e1 e2 e3`).

## Catatan metodologi

- Setiap waktu adalah **median** dari beberapa kali pengulangan, setelah satu kali pemanasan, dengan *garbage collector* dimatikan selama pengukuran.
- A1 dilewati jika jumlah panggilannya diprediksi melebihi batas (`a1_batas_panggilan`), karena waktunya terlalu lama.
- Setiap kueri di E2 dan E3 diperiksa otomatis: B1, B2, dan B3 harus menghasilkan jarak dan himpunan kandidat yang sama. Jika berbeda, program berhenti dengan error.
- Data uji dibuat dengan *seed* tetap (42, 43, dan 99 untuk kalibrasi), sehingga hasilnya bisa diulang.
- Hasil di folder `hasil/` hanya berlaku untuk mesin tempat eksperimen dijalankan. Jalankan semua eksperimen di **satu laptop yang sama**, dengan program lain ditutup.

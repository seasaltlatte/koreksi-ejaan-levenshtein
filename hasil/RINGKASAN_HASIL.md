# Ringkasan Hasil Eksperimen (Run 1, 23 November 2026)

**Lingkungan uji:**
- Mesin: Windows 11, Intel64 Family 6 Model 186, CPython 3.14.5 (lihat `mesin.json`)
- Kamus: Sastrawi `kata-dasar.txt`, 29.596 kata setelah dibersihkan, rata-rata panjang 6,84 huruf
- Setiap waktu adalah median dari 5 kali pengulangan

Semua kueri lolos pemeriksaan otomatis: A1 = A2 = A3, dan B1 = B2 = B3 (jarak dan himpunan kandidat).

---

## RQ1: Divide and Conquer vs Program Dinamis (`gambar_e1.png`)

| Panjang kata | A1 D&C | A2 memo | A3 tabel | Panggilan A1 (terukur = teori) |
|---|---|---|---|---|
| 5 | 0,25 ms | 0,016 ms | 0,005 ms | 2.524 |
| 7 | 8,66 ms | 0,031 ms | 0,007 ms | 72.958 |
| 9 | **292,7 ms** | 0,034 ms | 0,010 ms | 2.193.844 |
| 30 | tidak dijalankan | 0,42 ms | 0,12 ms | |

**Temuan:**
- Jumlah panggilan A1 **persis sama** dengan rumus rekurens C(i,j) = 1 + C(i−1,j) + C(i,j−1) + C(i−1,j−1) di semua panjang kata.
- Jumlah panggilan naik sekitar 5,5 kali setiap panjang kata bertambah 1. Ini mendekati batas teoretis (3+2√2) ≈ 5,83 dan jauh di bawah batas longgar 9 (dari O(3^(m+n))).
- Pada panjang 9, A3 sekitar 28.000 kali lebih cepat daripada A1.
- A2 dan A3 sama-sama O(m·n). Jumlah operasinya persis (m+1)² dan m², tetapi A3 sekitar 3–4 kali lebih cepat karena tidak ada *overhead* rekursi.

## RQ2: Strategi pencarian kandidat (`gambar_e2.png`, `gambar_e3.png`)

**Kamus penuh, 29.596 kata:**

| Jarak minimum | B1 Brute Force | B2 Branch and Bound | B3 BFS |
|---|---|---|---|
| 1 (n = 19 kueri) | 199,3 ms | 47,3 ms (36% kata dihitung) | **0,08 ms** |
| 2 (n = 11 kueri) | 277,7 ms | 104,1 ms (61% kata dihitung) | **63,1 ms** |

**Temuan:**
- Waktu B1 dan B2 naik hampir linear terhadap ukuran kamus. Waktu B3 praktis tidak berubah.
- Efektivitas B2 bergantung pada panjang kata. Pemangkasan paling **lemah** untuk kata 5–7 huruf, karena di situlah kata kamus paling banyak. Pemangkasan paling **kuat** untuk kata pendek atau panjang.
- **Temuan tak terduga:** untuk jarak 2, BFS kalah dari Branch and Bound pada kata panjang. Kedua strategi seimbang di m ≈ 9 (sekitar 84 ms). Pada m = 10–14, B2 lebih cepat, karena jumlah string BFS tumbuh sekitar m², sedangkan kata kamus yang sepanjang itu sedikit.

## (Opsional) Titik potong B1 vs B3 (`gambar_rq3.png`, `rq3_titik_potong.csv`)

> **Versi sederhana (24 November 2026):** bagian ini **bukan** rumusan masalah artikel. Paling banyak dipakai sebagai satu kalimat di Pembahasan atau Saran.

Konstanta kalibrasi dihitung dari data terpisah (*seed* 99, kamus 2.000 kata): c₁ = 1,58×10⁻⁷ dan c₂ = 4,31×10⁻⁸.

| m | Jarak | D* empiris | D* prediksi | Rasio |
|---|---|---|---|---|
| 4 | 2 | 3.485 | 2.181 | 0,63 |
| 5 | 2 | 4.089 | 3.255 | 0,80 |
| 6 | 2 | 5.197 | 4.546 | 0,87 |
| 7 | 2 | 5.876 | 6.052 | 1,03 |
| 8 | 2 | 7.555 | 7.773 | 1,03 |
| 10 | 2 | 9.919 | 11.862 | 1,20 |
| 3–9 | 1 | 10–11 | 7–20 | 0,72–1,86 |

**Temuan:**
- Untuk jarak 2, prediksi model meleset paling banyak 37%, dan untuk m = 6–8 hanya meleset 3–13%. Titik potongnya (3.500–10.000 kata) **berada di dalam rentang yang diukur**, jadi benar-benar teramati.
- Untuk jarak 1, D* sekitar 10 kata. Angka ini **hasil ekstrapolasi** dari regresi, karena kamus terkecil yang diuji 1.000 kata. Artinya, BFS sudah lebih cepat di semua ukuran kamus yang realistis.
- Pola rasionya sistematis: model meremehkan biaya BFS untuk kata pendek dan melebih-lebihkannya untuk kata panjang. Kemungkinan penyebabnya: (52m+26)^d tidak memperhitungkan string duplikat yang dibuang dan biaya *hash* yang tidak sebanding dengan m. Ini layak dibahas di artikel.

---

## Keterbatasan Run 1 (perlu diputuskan sebelum masuk artikel)

1. **Sampel kecil untuk jarak 2 di E3:** beberapa kelompok hanya berisi 1–5 kueri. Contohnya, lonjakan pada m = 5 berasal dari 1 kueri saja. Penyebabnya, banyak salah ketik 2 huruf ternyata berjarak 1 dari kata kamus lain. Pada versi sederhana, E3 **tidak diulang**. Keterbatasan ini ditulis di artikel. Kalau suatu saat ingin diulang: `python eksperimen.py --hanya e3 --e3-per-sel 20`.
2. **m adalah panjang kata salah,** bukan panjang kata asli. Ini perlu ditulis jelas di bagian Metodologi.
3. **Satu mesin dan satu kali run.** Angka waktu absolut hanya berlaku untuk laptop ini. Yang dianalisis di artikel adalah tren dan rasionya.

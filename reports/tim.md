# Laporan tim — Kelompok 1, kasus 01 Kerawanan pangan provinsi

Satu dokumen bersama, enam bagian. Angka harus dapat ditarik ulang dari `data/silver`, `data/gold`,
dan `log-keputusan.csv` yang sudah di-*commit*.

## Ringkasan
Proyek Capstone Data Wrangling Kelompok 1 berfokus pada **Kasus 01: Kerawanan Pangan Provinsi** (Klaster A: Pangan dan Kesehatan, Tujuan SDG 2: Tanpa Kelaparan). Kami mengolah 7 seri data indikator yang mencakup seri utama BPS tingkat provinsi (`var1473` Prevalensi Ketidakcukupan Konsumsi Pangan/PoU dan `var1474` Prevalensi Kerawanan Pangan Sedang/Berat berdasarkan FIES, 2017–2025) serta seri pembanding nasional dari World Bank WDI (`SN.ITK.DEFC.ZS` dan `SN.ITK.MSFI.ZS`, 2001–2024) dan WHO GHO (`NUTSTUNTINGPREV`, `NUTOVERWEIGHTPREV`, dan `NUTRITION_WH_2`, 1996–2024).

Temuan utama terkait kualitas data menunjukkan bahwa setelah standardisasi wilayah 38 provinsi dan koreksi katalog satuan kanonis `persen`, seluruh data mentah memiliki integritas lineage yang tinggi; panel provinsi terbukti lengkap 100% sejak tahun 2024, di mana 28 sel kosong pada periode 2017–2023 merupakan ketiadaan struktural pembentukan 4 Daerah Otonom Baru (DOB) Papua yang dipertahankan secara alami tanpa imputasi buatan, serta seluruh nilai ekstrem (outlier di Maluku dan Papua) mencerminkan kondisi riil kerentanan pangan wilayah kepulauan dan pedalaman yang dipertahankan utuh demi validitas evaluasi SDG nasional.

---

## Data dan lineage
* **Sumber dan Format Mentah:** Data mentah lapis *Bronze* berasal dari snapshot 20 Oktober 2026 yang tersusun atas **14 berkas mentah** yang terdaftar di `data/raw/MANIFEST.csv`, terdiri dari:
  * **BPS (5 berkas):** 2 berkas tabular CSV datar (`sdg2_2_1_1_v1473.csv`, `sdg2_2_1_2_v1474.csv`), 2 berkas JSON respons WebAPI (`sdg2_2_1_1_v1473.json`, `sdg2_2_1_2_v1474.json`), dan 1 berkas `manifest_asal.json`.
  * **World Bank / WDI (4 berkas):** 1 berkas JSON data observasi (`kelompok-07-hal-01.json`) dan 3 berkas JSON metadata indikator/sumber (`sumber.json`, `sumber2_indikator.json`, `sumber46_indikator.json`).
  * **WHO GHO (5 berkas):** 3 berkas CSV disagregasi indikator di `datadot/` (`5F8A486_NUTSTUNTINGPREV.csv`, `64E2430_NUTOVERWEIGHTPREV.csv`, `FC5231F_NUTRITION_WH_2.csv`) serta 2 berkas JSON kamus metadata di `datadot/` (`ddiindicators_skip0000.json`) dan `odata/` (`Indicator.json`).
* **Pembentukan Lineage (`_berkas_raw` dan `_sha256_raw`):**
  Penyematan lineage dilakukan di tahap ekstraksi (`src/ekstraksi/`) pada setiap pembaca (`bps_reader.py`, `wdi_reader.py`, `who_reader.py`) serta di `src/silver/builder.py` sebelum transformasi:
  * Atribut `_berkas_raw` mencatat jalur relatif berkas sumber terhadap folder `data/raw/` (contoh: `bps/2026-10-20/sdg2_2_1_1_v1473.csv` atau `who_gho/2026-10-20/datadot/FC5231F_NUTRITION_WH_2.csv`).
  * Atribut `_sha256_raw` diambil secara otomatis melalui `src.common.manifest.sha256_raw(berkas)` dan dicocokkan langsung dengan `data/raw/MANIFEST.csv` tanpa ditulis tangan, sehingga setiap sel Silver maupun Gold dapat ditelusuri balik ke berkas mentahnya.
* **Penanganan Multi-Format dan Snapshot (`K-003`, `K-014`):**
  BPS menyediakan pasangan CSV dan JSON untuk seri `var1473` dan `var1474` pada rilis 20 Oktober 2026. Observasi identik di-deduplikasi menjadi satu baris kanonik di Silver (`K-003`), dan jika terdapat revisi atau multi-snapshot di lapisan Gold maka snapshot terbaru dipertahankan (`K-014`).
* **Pemilihan Basis Data (SQLite) dan Perbandingan dengan JSON Mentah:**
  * **Alasan memilih SQLite:** Bersifat serverless (berbasis berkas lokal data/capstone.sqlite) tanpa perlu menjalankan server basis data terpisah, mudah direplikasi lewat pipeline Python, dan menjaga repositori tetap ringan karena berkas .sqlite diabaikan di .gitignore
  * **Perbandingan dengan penyimpanan JSON mentah:** Menyimpan respons JSON mentah sebagai dokumen cocok untuk arsip mentah, tetapi kurang efisien untuk menegakkan primary key, tipe data eksplisit, agregasi lintas wilayah/periode, dan kueri rekonsiliasi berulang dibandingkan tabel relasional SQLite.
  * **Kesesuaian kasus:** Dataset Silver dan Gold bersifat tabular dan panel (`silver`, `panel_provinsi`, `tabel_nasional`, `tabel_nasional_lebar`, `rekonsiliasi`) yang sering di-kueri berdasarkan kunci utama dan dimensi waktu/wilayah, sehingga skema relasional lebih sesuai.
  * **Pemuatan dari pipeline (K-019):** tahap `sql` di `pipeline.py` (`src/sql/`) membangun ulang `data/capstone.sqlite` dari Parquet setiap kali pipeline dijalankan, memakai DDL `src/silver/skema_silver.sql` dan `src/gold/skema_gold.sql` (kunci primer dan `CHECK` rentang nilai). Baris dimuat dengan `INSERT` biasa sehingga kunci ganda menggagalkan pemuatan, bukan menimpa baris. Setelah pemuatan, jumlah baris dan jumlah kolom `nilai` setiap tabel dibandingkan dengan Parquet; kelima tabel cocok (1.439 / 628 / 114 / 30 / 36 baris, lihat `reports/ringkasan_pipeline.md`).

---

## Masalah data dan penanganannya

Berdasarkan proses audit data mentah, profiling statistik deskriptif, penyusunan Silver (`1.439` baris), dan pembentukan Gold (`628` baris panel provinsi, `114` baris nasional, `36` baris rekonsiliasi), berikut ringkasan masalah data yang terdokumentasi di `log-keputusan.csv` (`K-001` s.d. `K-019`).

### 1. Tabel Rekapitulasi Masalah Data

| No | Tipe Masalah | Seri Terdampak | Baris Terdampak | ID Log | Keputusan Wrangling | Alternatif yang Ditolak |
|---|---|---|:---:|:---:|---|---|
| 1 | Standardisasi Wilayah | `var1473`, `var1474` | 38 (provinsi terstandar) | K-001 | Memetakan nama wilayah BPS ke kode numerik dua digit $\times 100$ (susunan 38 provinsi tahun 2025) dan `9999` untuk Indonesia. | Mempertahankan penulisan nama lama BPS yang variatif. |
| 2 | Outlier & Patahan Seri | `var1473`, `var1474` | 45 outlier, 24 patahan (ditandai di Gold) | K-002, K-017 | Mempertahankan seluruh nilai ekstrem Maluku & Papua sebagai outlier asli (`is_outlier`) dan menandai patahan pemekaran DOB 2024 (`is_patahan`) tanpa menghapus baris. | Menghapus baris outlier atau melakukan winsorizing/imputasi nilai ekstrem. |
| 3 | Multi-snapshot / Duplikat Format | Semua seri | 0 (1.439 unik di Silver) | K-003, K-014 | Deduplikasi pasangan kunci identik (CSV/JSON) menjadi satu observasi kanonik; mempertahankan snapshot terbaru bila ada revisi. | Menyimpan data ganda sebagai baris duplikat atau merata-ratakan antar-snapshot. |
| 4 | Granularitas Rincian WHO | `NUTSTUNTINGPREV`, `NUTOVERWEIGHTPREV`, `NUTRITION_WH_2` | 697 (disisihkan dari Gold, tetap di Silver) | K-004, K-010, K-012, K-015 | Menyimpan seluruh 73 rincian WHO di Silver; menyaring 697 baris subkelompok di Gold sehingga hanya agregat total balita (`SEX=TOTAL` / `SEX=TOTAL; AGE=TOTAL`) yang masuk Gold. | Membuang subkelompok langsung di Silver atau merata-ratakan subkelompok usia/gender. |
| 5 | Celah Panel & Missing Struktural | `var1473`, `var1474` | 56 sel struktural (28/seri, tidak diimputasi) | K-005, K-011 | Mempertahankan panel tidak seimbang alami (`628` baris) tanpa imputasi angka buatan pada 4 DOB Papua (2017–2023); memisahkan 18 baris nasional (`9999`) ke `tabel_nasional`. | Melakukan backcasting/interpolasi buatan atau memangkas panel menjadi 34 provinsi. |
| 6 | Format Satuan Katalog | WDI (`SN.ITK.DEFC.ZS`, `SN.ITK.MSFI.ZS`) | 34 baris WDI (katalog 2 seri) | K-006 | Menetapkan satuan kanonis `persen` untuk ketujuh seri; satuan WDI yang kosong diisi dari judul indikator (*Percentage of population*). | Membiarkan satuan kosong (`tidak_ada`) atau menebak dari besaran angka. |
| 7 | Kode SDG Tidak Lengkap | WDI (`SN.ITK.DEFC.ZS`, `SN.ITK.MSFI.ZS`) | 2 seri WDI | K-007 | Melengkapi kode SDG WDI: `SN.ITK.DEFC.ZS` = `2.1.1` (PoU) dan `SN.ITK.MSFI.ZS` = `2.1.2` (FIES). | Membiarkan kode SDG kosong (`—`). |
| 8 | Granularitas Periode | Seluruh 7 seri | 0 | K-008, K-016 | Mempertahankan granularitas tahunan murni (`^\d{4}$`); menolak agregasi buatan dari periode non-tahunan. | Merata-ratakan periode semesteran/bulanan menjadi tahunan. |
| 9 | Duplikasi Kunci Nilai Beda | `NUTRITION_WH_2` (2008) | 1 | K-009 | Menahan sementara baris `15,7` dan mempertahankan `16,3` pada dimensi kunci kembar WHO 2008 (`DIM_SEX=MALE, DIM_AGE=MONTHS24-35`) agar kunci primer Silver unik. | Mengubah label secara inferensi atau memakai `keep='last'` tanpa catatan audit. |

---

### 2. Temuan Terpenting dan Analisis Penanganan

#### A. Celah Panel: Ketiadaan Struktural vs Missing Murni (K-005)
* **Kerangka Grid:** Pembentukan grid teoritis 38 provinsi $\times$ 9 periode (2017–2025) menghasilkan ukuran 342 sel observasi per seri utama BPS (total 684 sel untuk `var1473` dan `var1474`).
* **Keterisian Panel:**
  * Periode **2017–2023** memiliki tingkat kelengkapan **89,47%** (34 dari 38 provinsi terisi penuh 100% tanpa ada satu pun nilai kosong pada provinsi lama).
  * Periode **2024–2025** memiliki tingkat kelengkapan **100,00%** (*balanced panel* penuh 38 provinsi).
* **Identifikasi 28 Sel Kosong:** Seluruh 28 sel kosong per seri (total 56 sel) terlokalisasi secara eksklusif pada 4 Daerah Otonom Baru (DOB) di Papua: Papua Barat Daya (`9200`), Papua Selatan (`9500`), Papua Tengah (`9600`), dan Papua Pegunungan (`9700`) selama periode 2017–2023 (7 tahun).
* **Penetapan Status:** Ketiadaan data ini diklasifikasikan sebagai **ketiadaan struktural (*structural absence*)**, bukan *missing value* akibat kelalaian survei, karena entitas administratif 4 DOB baru dibentuk secara legal pada akhir 2022 (UU No. 14, 15, 16, 29 Tahun 2022) dan data statistiknya baru diterbitkan resmi oleh BPS pada publikasi tahun 2024. Panel resmi dinyatakan lengkap sejak tahun **2024**.
* **Strategi Penanganan:** Sesuai K-005, tim menolak imputasi buatan (interpolasi/KNN/backcasting) karena karakteristik geografis pegunungan Papua yang sangat spesifik akan menghasilkan halusinasi data yang menyesatkan. Data dibiarkan berstatus panel tidak seimbang alami. Baris agregat nasional Indonesia (`9999`, 18 baris) dipisahkan agar tidak menimbulkan bias pembobotan atau *double-counting*.

#### B. Klasifikasi Anomali: Outlier Asli vs Patahan Seri (K-002)
* Dari deteksi statistik (metode IQR dengan ambang $1.5 \times \text{IQR}$ dan *z-score*), ditemukan **61 calon anomali** pada seri utama. Melalui penelusuran kontekstual, anomali tersebut dipisahkan menjadi dua kategori:
  1. **Outlier Asli (45 observasi):** Terkonsentrasi pada provinsi kepulauan (Maluku) dan wilayah pedalaman Papua dengan angka prevalensi ketidakcukupan konsumsi pangan jauh melampaui rata-rata nasional. Data ini dipertahankan utuh karena mencerminkan realitas kerentanan pangan dan beban logistik riil wilayah terluar.
  2. **Patahan Seri (16 observasi profiling; 24 baris bertanda `is_patahan` di Gold):** Terjadi loncatan nilai serentak pada tahun 2024 di provinsi induk Papua (`9100` Papua Barat dan `9400` Papua) akibat pemisahan 4 DOB baru, disertai penandaan sel awal DOB Papua di `panel_provinsi.parquet` (`is_patahan = True`). Nilai ditandai tanpa mengubah angka aslinya (`K-002`, `K-017`).

#### C. Deduplikasi Multi-Format dan Vintage Data (K-003, K-009, K-014)
* Data mentah BPS pada snapshot 20 Oktober 2026 hadir dalam dua format (CSV dan JSON). Pemeriksaan sidik hash dan kesamaan kunci memastikan observasi identik dipertahankan satu kali di Silver (`K-003`), dan bila terdapat revisi antar-snapshot di Gold maka nilai terbaru dipertahankan (`K-014`).
* Pada seri `NUTRITION_WH_2` (WHO GHO 2008), ditemukan kasus khusus dua baris mentah dengan kunci identik (`DIM_SEX=MALE`, `DIM_AGE=MONTHS24-35`) namun memiliki nilai berbeda (15,7 vs 16,3). Untuk menjamin integritas keunikan kunci Silver, baris 15,7 ditahan sementara (dampak 1 baris) dengan catatan transparan, menunggu konfirmasi metadata lebih lanjut.

#### D. Harmonisasi Katalog, Satuan, dan Metadata (K-006, K-007, K-008, K-010, K-015)
* **Koreksi Satuan (K-006):** Seluruh 7 seri indikator Kasus 01 diseragamkan ke satuan kanonis **`persen`**. Indikator WDI (`SN.ITK.DEFC.ZS` dan `SN.ITK.MSFI.ZS`) yang berstatus satuan kosong di katalog awal berhasil dikoreksi menjadi persen berdasarkan teks judul indikator (*Percentage of population*), dengan seluruh observasi berada pada rentang valid $0.0 \le \text{nilai} \le 100.0$.
* **Pelengkapan Kode SDG (K-007):** Melengkapi kode SDG WDI yang awalnya kosong (`—`) menjadi **2.1.1** untuk PoU (`SN.ITK.DEFC.ZS`) dan **2.1.2** untuk FIES (`SN.ITK.MSFI.ZS`).
* **Granularitas Periode (K-008):** Terverifikasi bahwa ketujuh seri merupakan data tahunan murni (regex `^\d{4}$`), sehingga tidak dilakukan agregasi atau perataan buatan dari data bulanan/semesteran.
* **Preservasi Rincian Silver (K-010, K-015):** Lapisan Silver mempertahankan seluruh **73 rincian** dimensi WHO GHO untuk menjaga keterlacakan data mentah secara maksimal; penyaringan ke agregat total balita (`697` baris disisihkan di `K-015`, setelah rancangan awal `574` baris di `K-004`) didelegasikan sepenuhnya ke lapisan Gold.

---

## Integrasi dan rekonsiliasi
Integrasi mempertemukan seri utama BPS (provinsi dan nasional) dengan pembanding nasional WDI dan WHO GHO. Semua angka di bagian ini dapat ditarik ulang dari `data/gold/` setelah `python pipeline.py`.

### Pemilihan satu nilai per sel (K-014 s.d. K-017)
Silver menyimpan 1.439 baris, termasuk seluruh subkelompok WHO. `src/gold/aturan_pilih.py` menerapkan aturan secara berurutan, dan dampaknya ditulis otomatis ke `log-keputusan.csv`:

| Keputusan | Aturan | Baris disisihkan |
|---|---|---:|
| K-014 | Snapshot terbaru per sel | 0 |
| K-016 | Periode tahunan murni | 0 |
| K-015 | Rincian sebanding: BPS/WDI `Total`, stunting/overweight `SEX=TOTAL`, wasting `SEX=TOTAL; AGE=TOTAL` | 697 |
| K-017 | Penanda outlier/patahan, tanpa membuang baris | 0 |

Hasilnya 742 baris terpilih (628 panel provinsi + 114 nasional), dan 697 baris subkelompok WHO tetap hanya di Silver. Hasil aturan ini dicocokkan dengan Gold kanonis di `src/gold/builder.py`; bila berbeda, pipeline berhenti.

### Gold kanonis (K-019)
| Tabel | Baris | Isi |
|---|---:|---|
| `panel_provinsi` | 628 | 38 provinsi × 2017–2025 × `var1473`/`var1474`, bentuk panjang, dengan `status_anomali`, `is_outlier` (45), `is_patahan` (24) |
| `tabel_nasional` | 114 | 7 seri nasional berdampingan (BPS 9+9, WDI 24+10, WHO 25+25+12), dengan lineage |
| `tabel_nasional_lebar` | 30 | Tampilan lebar 1996–2025, satu kolom per seri |
| `rekonsiliasi` | 36 | BPS vs WDI per tahun, beserta selisih, kategori, dan penjelasan |

### Rekonsiliasi BPS vs WDI (K-018)
Pasangan ditetapkan dari definisi SDG yang sama: **PoU** `var1473` ↔ `SN.ITK.DEFC.ZS` (2.1.1) dan **FIES** `var1474` ↔ `SN.ITK.MSFI.ZS` (2.1.2). Tahun 2017–2024 berpasangan (16 baris). Tahun yang hanya ada di satu sisi (WDI 2001–2016, dan BPS 2025 yang belum dirilis WDI) tetap ditulis dengan kategori `tanpa pasangan` (20 baris). Selisihnya dijelaskan, tidak dihapus.

| Tahun | BPS PoU | WDI PoU | Selisih | BPS FIES | WDI FIES | Selisih |
|---|---:|---:|---:|---:|---:|---:|
| 2017 | 8,23 | 6,0 | +2,23 | 8,66 | 7,6 | +1,06 |
| 2018 | 7,92 | 6,0 | +1,92 | 6,86 | 7,0 | −0,14 |
| 2019 | 7,63 | 6,4 | +1,23 | 5,42 | 5,8 | −0,38 |
| 2020 | 8,34 | 6,6 | +1,74 | 5,12 | 5,1 | +0,02 |
| 2021 | 8,49 | 6,7 | +1,79 | 4,79 | 4,9 | −0,11 |
| 2022 | 10,21 | 6,6 | +3,61 | 4,85 | 4,7 | +0,15 |
| 2023 | 8,53 | 6,5 | +2,03 | 4,50 | 4,5 | 0,00 |
| 2024 | 8,27 | 6,3 | +1,97 | 4,02 | 4,2 | −0,18 |

* **PoU: metode berbeda.** Angka BPS konsisten lebih tinggi daripada WDI, dengan selisih rata-rata +2,06 poin persen. BPS menghitung langsung dari konsumsi kalori SUSENAS, sedangkan WDI/FAO memakai model distribusi parametrik dengan parameter DEC global yang menghaluskan fluktuasi tahunan. Selisih terbesar terjadi pada 2022 (+3,61), saat angka BPS melonjak ke 10,21 sementara WDI tetap 6,6. Lonjakan ini perlu dicek terhadap catatan rilis SUSENAS 2022 sebelum disimpulkan.
* **FIES: metode berbeda.** Kedua seri berimpit; sejak 2018 selisihnya tidak lebih dari 0,4 poin persen. Satu-satunya selisih besar ada pada 2017 (+1,06). BPS memakai modul FIES SUSENAS dengan kalibrasi nasional, sedangkan WDI/FAO memakai data dan kalibrasi skala global.
* **WHO tidak direkonsiliasi.** Stunting, overweight, dan wasting balita (SDG 2.2) mengukur status gizi anak, bukan akses pangan rumah tangga. Ketiganya disandingkan di `tabel_nasional` sebagai konteks dengan kategori `definisi berbeda`, dan selisihnya terhadap PoU/FIES tidak dihitung sebagai pasangan rekonsiliasi.
* **Catatan revisi vintage WDI:** pengujian kategori `vintage berbeda` menggunakan arsip 142 rilis WDI belum dikerjakan dalam lingkup pipeline saat ini (dicatat pada bagian Keterbatasan).

---

## Validasi dan reproduksibilitas
* **Validasi, Skema, dan Pengujian:**
  * Seluruh data Silver, Gold, dan SQLite diverifikasi dengan **19 aturan validasi otomatis** (`src/validasi/`): **12 aturan Silver** (skema Pandera, rentang `0–100`, satuan `persen`, kunci primer 6 dimensi, keunikan panel BPS, format periode `^\d{4}$`, kode wilayah 38 provinsi + `9999`, format SHA-256 64-karakter, non-null, whitelist sumber, 7 seri Kasus 01, ketersediaan agregat TOTAL WHO), **6 aturan Gold & rekonsiliasi** (kunci unik panel & nasional, satuan tunggal per indikator, keterlacakan 100% ke Silver, seluruh baris rekonsiliasi terjelaskan tanpa `belum terjelaskan`, rentang `0–100`), dan **1 aturan SQL** (kecocokan baris 5 tabel SQLite vs Parquet). Hasil: **19/19 aturan LOLOS (100%)** (`reports/validasi.md`).
  * Pemeriksaan skema minimal starter:
    ```bash
    python -m src.common.skema data/silver/silver.parquet
    # LOLOS  1,439 baris, 7 seri, 39 wilayah, 6 berkas sumber
    ```
  * Unit test (`python -m unittest discover -s tests`): **25 tes lolos** dalam `0,7 detik`.
* **Keterulangan dan Waktu Jalan:**
  * Satu perintah `python pipeline.py` menjalankan ekstraksi → Silver → Gold → SQL → validasi dari data mentah dan menulis `reports/ringkasan_pipeline.md`. Total waktu eksekusi dari nol terukur **1,8 detik** pada run terakhir (`durasi_detik: 1.8` di `results/124450088/metrics.json`; sekitar `1,8–5,2 detik` tergantung kondisi cache impor Python, dengan tahap ekstraksi–SQL selesai dalam `0,5 detik`), dan seluruh berkas keluaran identik byte demi byte pada klon bersih (`reports/reproduksi.md`).
* **Perintah Reproduksi:**
  ```bash
  git clone https://github.com/elsa03-07/dw-kelompok-01.git && cd dw-kelompok-01
  python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
  pip install -r requirements.txt
  python unduh_data.py --kasus 1
  python pipeline.py
  python -m src.common.skema data/silver/silver.parquet
  ```
* **Keterbatasan yang Tersisa:**
  * **Tahap 7 (Skala & arsip 142 rilis WDI):** analisis revisi seri pembanding antar-142 rilis WDI (`python unduh_data.py --arsip-wdi`) untuk menguji kategori `vintage berbeda` serta perbandingan performa `pandas` vs `DuckDB`/`Dask` di `src/skala/` belum sempat dikerjakan sehingga tidak disajikan.
  * **Observasi duplikat WHO 2008 (`K-009`):** satu baris `NUTRITION_WH_2` tahun 2008 (`DIM_SEX=MALE`, `DIM_AGE=MONTHS24-35`, nilai `15,7` vs `16,3`) masih ditahan sementara (`16,3` dipertahankan) menunggu klarifikasi metadata resmi dari produsen data.
  * **Arsitektur baca Silver:** `src/silver/builder.py` masih membaca berkas mentah langsung dengan lineage yang sama, sementara `src/ekstraksi/` berperan memvalidasi kelengkapan dan jumlah baris seluruh 14 berkas `MANIFEST.csv`.

---

## Pembagian kerja
Sesuai Kontrak Tim dan pembagian peran di DSWorkbench, berikut adalah kontribusi spesifik setiap anggota kelompok:

| Anggota | NIM | Komponen | Tugas sampingan | Bagian laporan yang ditulis |
|---|---|---|---|---|
| NI MADE OKTA VIOLA DARMA PUTRI | 124450005 | Transformasi dan panel | Penjaga Data & Evaluasi | *Integrasi dan rekonsiliasi* (panel provinsi `628` baris, tabel nasional `114` baris, harmonisasi katalog `K-006` s.d. `K-013`) |
| GH. MIKAEL NIKO ANTONI SETIADI | 124450025 | Integrasi, penyimpanan, dan skala | Analis Utama | *Integrasi dan rekonsiliasi* (perumusan pasangan BPS vs WDI/WHO & interpretasi kategori selisih) |
| Raihan Azwar Faqih Wijaya | 124450032 | Reproduksi & Demo | Reproduksi & Demo | *Validasi dan reproduksibilitas* (uji klon bersih `reports/reproduksi.md`, rekonsiliasi `K-018`, dan SQL `K-019`) |
| DAFFA KHARISMA ADZANA | 124450061 | Profil dan pembersihan | Penjaga Data & Evaluasi | *Masalah data dan penanganannya* & *Validasi* (profiling, anomaly/missing `K-002`/`K-005`, aturan `K-014`–`K-017`, `19` aturan Pandera) |
| Elsa Sitorus | 124450088 | Validasi dan dokumentasi | Koordinator | *Ringkasan*, *Validasi dan reproduksibilitas*, *Pembagian kerja*, pemeliharaan `docs/data-dictionary.md`, serta integrasi laporan akhir |
| Zannuba Arifah Ilman | 124450112 | Ekstraksi dan lineage | Integrator | *Data dan lineage* (`src/ekstraksi/`, pemetaan wilayah `K-001`, pembaca 14 berkas & lineage `_berkas_raw`/`_sha256_raw`) |


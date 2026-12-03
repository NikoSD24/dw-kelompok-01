# AI_LOG — Kelompok 1 (Kasus 01: Kerawanan Pangan Provinsi)

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Bravais, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda ubah dari keluarannya.
Bila seorang anggota tidak memakai AI, tulis satu baris pernyataan itu pada tabel log di bawah.

## Daftar Anggota & Tugas Komponen

| NIM | Nama | Komponen & Tugas Utama | Status AI_LOG |
|---|---|---|---|
| 124450005 | NI MADE OKTA VIOLA DARMA PUTRI | Transformasi dan panel (katalog 7 seri, `K-006`–`K-013`, pembentuk panel/nasional Gold) | Terisi (1 entri) |
| 124450025 | GH. MIKAEL NIKO ANTONI SETIADI | Integrasi, penyimpanan, dan skala (analis utama, pemisahan `9999`, rancangan kategori rekonsiliasi) | Terisi (1 entri) |
| 124450032 | Raihan Azwar Faqih Wijaya | Reproduksi & Demo (uji klon bersih, rekonsiliasi `K-018`, SQLite `K-019`) | Terisi (3 entri) |
| 124450061 | DAFFA KHARISMA ADZANA | Profil dan pembersihan (profiling, anomali `K-002`/`K-017`, grid `K-005`, aturan Gold `K-014`–`K-016`, validasi Pandera) | Terisi (5 entri) |
| 124450088 | Elsa Sitorus | Validasi dan dokumentasi; Koordinator (`K-001`, `docs/data-dictionary.md`, `reports/tim.md`, koordinasi DoD & PR) | Terisi (3 entri) |
| 124450112 | Zannuba Arifah Ilman | Ekstraksi dan lineage; Integrator (`src/ekstraksi/` 14 berkas BPS/WDI/WHO, `_berkas_raw`/`_sha256_raw`) | Terisi (1 entri) |

## Log Pemakaian AI

| Tanggal | Siapa (NIM) | Alat | Untuk apa | Apa yang diubah dari keluarannya |
|---|---|---|---|---|
| 2026-11-18 | 124450005 — NI MADE OKTA VIOLA DARMA PUTRI | opencode | Memeriksa satuan, kode SDG, dan jenis periode tujuh seri dari metadata mentah; menyusun katalog dan skrip verifikasi (`K-006` s.d. `K-008`) | Menetapkan satuan `persen` untuk WDI dari judul indikator, mengisi kode SDG `2.1.1`/`2.1.2`, menolak agregasi periode non-tahunan, dan menyesuaikan rentang nilai dengan hasil hitung ulang di `reports/backlog/124450005/katalog_seri_terverifikasi.csv` |
| - | 124450025 — GH. MIKAEL NIKO ANTONI SETIADI | *Belum diisi oleh anggota* | Komponen Integrasi, penyimpanan, dan skala (analisis utama, pemisahan wilayah `9999`, serta perumusan pasangan dan kategori rekonsiliasi BPS vs WDI/WHO) | *Belum diisi — wajib diisi sendiri oleh `124450025` sebelum 6 Des 23.59 WIB (cantumkan alat AI yang dipakai beserta perubahannya, atau nyatakan secara jujur jika tidak memakai AI)* |
| 2026-11-21 | 124450032 — Raihan Azwar Faqih Wijaya | Antigravity AI | Penyusunan metrik hasil reproduksi pipeline dan draf laporan Sprint 1 komponen Reproduksi & Demo (didukung Koordinator) | Menyesuaikan metrik hash `MANIFEST.csv` 14 berkas, mencatat durasi eksekusi riil 0,3 detik pada lingkungan lokal, dan mendokumentasikan kendala sakit sesuai Kontrak Tim |
| 2026-11-28 | 124450032 — Raihan Azwar Faqih Wijaya | Claude (Claude Code) | Menyusun perbaikan Sprint 2 di PR #84 (T-28, T-29, T-30): tabel rekonsiliasi `src/gold/rekonsiliasi.py`, draf bagian Integrasi dan rekonsiliasi di `reports/tim.md` serta keputusan `K-018`, dan teks kartu serta Log Sprint di Papan Tim | Menjalankan ulang `python pipeline.py` dari klon bersih (19/19 aturan lolos) sebelum merge; setelah dicek ulang, penjelasan selisih PoU dan FIES yang ditulis AI di `PASANGAN` tidak didukung metadata WDI di repo, sehingga di demo disampaikan sebagai dugaan dan belum diubah di kode |
| 2026-11-30 | 124450032 — Raihan Azwar Faqih Wijaya | Claude (Claude Code) | Persiapan Demo Sprint 2 (T-30): penjelasan alur repo, naskah demo, dan pengecekan isi Parquet setelah pipeline dijalankan ulang | Mengganti perintah `python -m src.sql` yang gagal dengan `python -c "from src import sql; sql.jalankan()"`; memeriksa bahwa rata-rata tiga tahun terpusat BPS untuk FIES sama dengan WDI pada 2018–2024, sedangkan PoU tetap dinyatakan sebagai dugaan; memastikan perbedaan Parquet hanya pada versi pandas di metadata (3.0.6 vs 3.1.1) |
| 2026-11-08 | 124450061 — DAFFA KHARISMA ADZANA | Antigravity AI | Skrip profiling awal JSON & CSV BPS | Menyesuaikan fungsi serialisasi `json.dumps` untuk kolom *nested* `dict`/`list` |
| 2026-11-12 | 124450061 — DAFFA KHARISMA ADZANA | Antigravity AI | Otomasi deteksi anomali IQR/z-score & visualisasi deret waktu (`K-002`) | Menyesuaikan parameter batas `1.5 × IQR`, menambahkan klasifikasi patahan seri pemekaran DOB Papua 2024, dan menyesuaikan API boxplot `tick_labels` |
| 2026-11-17 | 124450061 — DAFFA KHARISMA ADZANA | Antigravity AI | Evaluasi grid 38 provinsi × periode, matriks kelengkapan panel, dan perumusan strategi missing value (`K-005`) | Menyesuaikan logika pemisahan `wilayah_kode` `9999` (Indonesia), menetapkan klasifikasi sel kosong 4 DOB Papua 2017–2023 sebagai ketiadaan struktural, dan mencatat keputusan `K-005` |
| 2026-11-21 | 124450061 — DAFFA KHARISMA ADZANA | Antigravity AI | Penyusunan skema SQL Silver (DDL & loader), implementasi 12 aturan validasi Pandera di pipeline, dan dokumentasi kamus data | Merancang DDL *primary key* komposit 6 dimensi, mengintegrasikan validasi ke `pipeline.py`, dan menyusun penelusuran lineage baris riil |
| 2026-11-24 | 124450061 — DAFFA KHARISMA ADZANA | Antigravity AI | Perancangan aturan satu nilai per sel Gold (`src/gold/aturan_pilih.py`), penyaringan rincian sebanding, dan pembentukan panel Gold (`K-014`–`K-017`) | Menyusun logika pemilihan snapshot terbaru, menyaring 697 baris sub-rincian WHO tetap di Silver, mempertahankan penanda `is_outlier`/`is_patahan`, dan mencatat keputusan `K-014`–`K-017` |
| 2026-11-21 | 124450088 — Elsa Sitorus | Antigravity AI | Perumusan Sprint Goal, pemutakhiran data dictionary 11 kolom Silver, penyusunan draf awal `reports/tim.md`, dan sinkronisasi metrik | Mengintegrasikan keputusan `K-001` s.d. `K-010` ke kamus data, memverifikasi rekapitulasi numerik dan pembagian kerja pada laporan tim, serta menyelaraskan dengan skema starter |
| 2026-11-29 | 124450088 — Elsa Sitorus | Antigravity AI | Penelusuran komentar revisi dosen pada rekonsiliasi Gold, kamus data, dan pemulihan hak akses folder kerja Windows | Mengecek ulang struktur aktual `rekonsiliasi.parquet` dan `docs/data-dictionary.md`, mengembalikan alur kanonis 11 kolom rekonsiliasi di repo, serta memperbarui metrik komponen |
| 2026-12-01 | 124450088 — Elsa Sitorus | Antigravity AI | Audit repo sebelum Sprint 3, pemindahan catatan Sprint 1, perbaikan tes kamus data, serta penyusunan `reports/tim.md` dan `reports/individu/124450088.md` | Menghapus blok tabel duplikat `GOLD_COLUMNS` di `docs/data-dictionary.md` agar `25/25` unit test lulus, mengoreksi jumlah berkas mentah (`14` berkas di `MANIFEST.csv`) dan contoh jalur `_berkas_raw` pada `reports/tim.md`, serta menarik angka dan waktu jalan riil langsung dari `pipeline.py` dan Parquet |
| - | 124450112 — Zannuba Arifah Ilman | Antigravity AI | Komponen Ekstraksi dan lineage (`src/ekstraksi/` untuk 14 berkas BPS, WDI, WHO GHO, penyematan `_berkas_raw`/`_sha256_raw`, dan draf `src/gold/nasional.py`) 

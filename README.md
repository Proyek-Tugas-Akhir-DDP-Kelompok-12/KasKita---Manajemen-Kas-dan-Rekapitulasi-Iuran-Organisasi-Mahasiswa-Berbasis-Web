# KasKita — Aplikasi Manajemen Kas & Rekapitulasi Iuran Organisasi

Halo! 👋 **KasKita** adalah aplikasi web sederhana berbasis **Streamlit** yang kami buat untuk membantu bendahara organisasi mahasiswa dalam mencatat uang kas masuk/keluar, mendata anggota, memverifikasi pembayaran iuran, mengecek siapa yang sudah lunas atau masih menunggak, serta mengunduh laporan kas dalam format CSV.

Proyek ini dibuat untuk memenuhi **Tugas Akhir Dasar-Dasar Pemrograman (DDP) — Kelompok 12**.

## Tautan Aplikasi

- **Akses Aplikasi:** [https://m6qnxtjuhcwfwozg6gkgcm.streamlit.app](https://m6qnxtjuhcwfwozg6gkgcm.streamlit.app)
- **Repositori GitHub:** [https://github.com/Proyek-Tugas-Akhir-DDP-Kelompok-12/KasKita---Manajemen-Kas-dan-Rekapitulasi-Iuran-Organisasi-Mahasiswa-Berbasis-Web](https://github.com/Proyek-Tugas-Akhir-DDP-Kelompok-12/KasKita---Manajemen-Kas-dan-Rekapitulasi-Iuran-Organisasi-Mahasiswa-Berbasis-Web)

---

## Fitur Utama

1. **Beranda (Dashboard)** — Menampilkan saldo saat ini, total pemasukan, total pengeluaran, notifikasi iuran `menunggu` verifikasi, grafik saldo kumulatif, dan 5 transaksi terbaru.
2. **Transaksi** — Mencatat pemasukan tambahan atau pengeluaran (lengkap dengan validasi input) serta menghapus transaksi.
3. **Anggota** — Menambahkan data anggota (NIM & Nama) dengan pengecekan agar tidak ada NIM duplikat.
4. **Iuran** — Mencatat pembayaran iuran, melakukan verifikasi (**Setujui** / **Tolak**), serta memantau status `Lunas` / `Menunggak`, nominal tunggakan, dan persentase kepatuhan.
5. **Laporan** — Filter transaksi berdasarkan rentang tanggal, melihat saldo kumulatif periode, dan mengunduh `laporan_kas.csv`.

---

## Struktur File

- `app.py` — Antarmuka web (Streamlit) dan alur menu
- `logika.py` — Logika bisnis: OOP (`Transaksi`, `Pemasukan`, `Pengeluaran`), rekursi, & rekap iuran
- `requirements.txt` — Daftar library Python (`streamlit` & `pandas`)
- `README.md` — Dokumentasi proyek

---

## Konsep Pemrograman yang Dipakai

- **OOP (Inheritance):** `Transaksi` sebagai *parent class*, diturunkan ke `Pemasukan` (`+nominal`) dan `Pengeluaran` (`-nominal`).
- **Rekursi:** Fungsi `hitung_saldo_kumulatif_rekursif` untuk menghitung saldo berjalan di grafik dan tabel laporan.
- **Manipulasi Data & Validasi:** `pandas` untuk tabel dan ekspor CSV, serta validasi `try/except ValueError` dan cek duplikasi NIM.

---

## Cara Menjalankan di Laptop

1. `git clone [https://github.com/Proyek-Tugas-Akhir-DDP-Kelompok-12/KasKita---Manajemen-Kas-dan-Rekapitulasi-Iuran-Organisasi-Mahasiswa-Berbasis-Web.git](https://github.com/Proyek-Tugas-Akhir-DDP-Kelompok-12/KasKita---Manajemen-Kas-dan-Rekapitulasi-Iuran-Organisasi-Mahasiswa-Berbasis-Web.git)`
2. `cd KasKita---Manajemen-Kas-dan-Rekapitulasi-Iuran-Organisasi-Mahasiswa-Berbasis-Web`
3. `pip install -r requirements.txt`
4. `streamlit run app.py`

*Catatan: Data sementara disimpan di `st.session_state` (akan ter-reset jika halaman di-refresh). Gunakan tombol **Unduh CSV** di menu **Laporan** untuk menyimpan data.*

## Pengujian

File `uji_logika.py` berisi 6 skenario uji untuk fungsi di `logika.py`.

```
python uji_logika.py -v
```

---

## Tim Pengembang (Kelompok 12)

- **Muhammad Hamdani** — `0110226001`
- **Muhammad Nabil** — `0110226018`
- **Muhammad Fathar Ikhsan** — `0110226034`
- **Zulfikar Syauki Nur** — `0110226033`

 ## Penggunaan AI

Dalam pengerjaan proyek ini, kami menggunakan bantuan Claude dan gemini untuk:

- membantu menyusun draf lapora dari kode proyek
- buat nyari referensi topik atau judul
- coding

Seluruh kode dan hasil dari AI sudah kami baca, uji, dan sesuaikan sendiri, dan kami memahami cara kerjanya.

from datetime import date

import pandas as pd
import streamlit as st

from logika import (
    Pemasukan,
    Pengeluaran,
    cek_status_iuran,
    filter_transaksi_tanggal,
    hitung_saldo,
    hitung_saldo_kumulatif_rekursif,
    verifikasi_pembayaran,
)

st.set_page_config(page_title="Kas Organisasi", page_icon="💰", layout="wide")

# Data hanya tersimpan selama halaman tidak di-refresh
for kunci in ("transaksi", "anggota", "pembayaran"):
    st.session_state.setdefault(kunci, [])


# ---------------------------------------------------------------- fungsi bantu
def rupiah(angka):
    tanda = "-" if angka < 0 else ""
    return f"{tanda}Rp{abs(angka):,.0f}".replace(",", ".")


def semua_transaksi():
    """Transaksi manual + iuran terverifikasi, urut tanggal."""
    nama = {a["nim"]: a["nama"] for a in st.session_state.anggota}
    iuran = [
        Pemasukan(
            p["tanggal"], p["nominal"], f"Iuran {nama.get(p['nim'], p['nim'])}"
        ).to_dict()
        for p in st.session_state.pembayaran
        if p["status"] == "terverifikasi"
    ]
    return sorted(st.session_state.transaksi + iuran, key=lambda t: t["tanggal"])


def beres(pesan):
    """Simpan pesan sukses lalu muat ulang supaya semua angka ikut terbarui."""
    st.session_state.pesan = pesan
    st.rerun()


def tabel(baris, kolom, kolom_uang=()):
    """Tampilkan data dengan judul kolom yang rapi dan format Rupiah."""
    df = pd.DataFrame(baris)[list(kolom)]
    for k in kolom_uang:
        df[k] = df[k].map(rupiah)
    st.dataframe(df.rename(columns=kolom), hide_index=True)


def isi_contoh():
    hari_ini = date.today().isoformat()
    st.session_state.anggota = [
        {"nim": "001", "nama": "Andi"},
        {"nim": "002", "nama": "Budi"},
        {"nim": "003", "nama": "Citra"},
    ]
    st.session_state.transaksi = [
        Pemasukan(hari_ini, 500000, "Dana awal").to_dict(),
        Pengeluaran(hari_ini, 150000, "Beli alat tulis").to_dict(),
    ]
    st.session_state.pembayaran = [
        {"id": 1, "nim": "001", "tanggal": hari_ini, "nominal": 20000, "status": "terverifikasi"},
        {"id": 2, "nim": "002", "tanggal": hari_ini, "nominal": 20000, "status": "menunggu"},
    ]


# --------------------------------------------------------------------- sidebar
with st.sidebar:
    st.title("💰 Kas Organisasi")
    menu = st.radio(
        "Menu",
        ["🏠 Beranda", "💸 Transaksi", "👥 Anggota", "🧾 Iuran", "📊 Laporan"],
    )
    st.divider()
    if not (st.session_state.transaksi or st.session_state.anggota):
        if st.button("Isi data contoh"):
            isi_contoh()
            beres("Data contoh dimuat.")
    st.caption("⚠️ Data hilang kalau halaman di-refresh. Unduh laporan secara berkala.")

if "pesan" in st.session_state:
    st.success(st.session_state.pop("pesan"), icon="✅")

data = semua_transaksi()
ringkas = hitung_saldo(data)
menunggu = [p for p in st.session_state.pembayaran if p["status"] == "menunggu"]
nama_per_nim = {a["nim"]: a["nama"] for a in st.session_state.anggota}

# --------------------------------------------------------------------- beranda
if menu == "🏠 Beranda":
    st.header("Ringkasan Kas")
    k1, k2, k3 = st.columns(3)
    k1.metric("💰 Saldo saat ini", rupiah(ringkas["saldo_akhir"]), border=True)
    k2.metric("📥 Total pemasukan", rupiah(ringkas["total_pemasukan"]), border=True)
    k3.metric("📤 Total pengeluaran", rupiah(ringkas["total_pengeluaran"]), border=True)

    if menunggu:
        st.warning(f"{len(menunggu)} pembayaran iuran menunggu verifikasi. Buka menu Iuran.")

    if data:
        st.subheader("Pergerakan saldo")
        saldo = pd.DataFrame(hitung_saldo_kumulatif_rekursif(data))
        # Ambil saldo terakhir di tiap tanggal
        st.line_chart(saldo.groupby("tanggal")["saldo_kumulatif"].last())
        st.subheader("5 transaksi terbaru")
        tabel(
            data[::-1][:5],
            {"tanggal": "Tanggal", "jenis": "Jenis", "nominal": "Nominal", "keterangan": "Keterangan"},
            ["nominal"],
        )
    else:
        with st.container(border=True):
            st.subheader("👋 Mulai dari sini")
            st.markdown(
                "1. **Anggota**: daftarkan nama dan NIM.\n"
                "2. **Iuran**: catat pembayaran, lalu verifikasi.\n"
                "3. **Transaksi**: catat pemasukan lain dan pengeluaran.\n"
                "4. **Laporan**: lihat saldo dan unduh CSV."
            )

# ------------------------------------------------------------------- transaksi
elif menu == "💸 Transaksi":
    st.header("Catat Transaksi")
    st.caption("Untuk pemasukan selain iuran dan semua pengeluaran.")
    with st.form("form_transaksi", clear_on_submit=True):
        jenis = st.radio("Jenis", ["Pemasukan", "Pengeluaran"], horizontal=True)
        k1, k2 = st.columns(2)
        tanggal = k1.date_input("Tanggal", date.today())
        nominal = k2.number_input("Nominal (Rp)", min_value=0, step=5000)
        keterangan = st.text_input("Keterangan", placeholder="Contoh: beli konsumsi rapat")
        if st.form_submit_button("Simpan transaksi", type="primary"):
            if not keterangan.strip():
                st.error("Keterangan wajib diisi.")
            else:
                kelas = Pemasukan if jenis == "Pemasukan" else Pengeluaran
                try:
                    trx = kelas(tanggal.isoformat(), nominal, keterangan.strip())
                except ValueError as e:
                    st.error(str(e))
                else:
                    st.session_state.transaksi.append(trx.to_dict())
                    beres(f"{jenis} {rupiah(nominal)} tersimpan.")

    if st.session_state.transaksi:
        with st.expander("🗑️ Salah input? Hapus transaksi"):
            daftar = st.session_state.transaksi
            pilih = st.selectbox(
                "Pilih transaksi",
                range(len(daftar)),
                format_func=lambda i: (
                    f"{daftar[i]['tanggal']} | {daftar[i]['jenis']} | "
                    f"{rupiah(daftar[i]['nominal'])} | {daftar[i]['keterangan']}"
                ),
            )
            if st.button("Hapus"):
                daftar.pop(pilih)
                beres("Transaksi dihapus.")

# --------------------------------------------------------------------- anggota
elif menu == "👥 Anggota":
    st.header("Data Anggota")
    with st.form("form_anggota", clear_on_submit=True):
        k1, k2 = st.columns(2)
        nim = k1.text_input("NIM").strip()
        nama = k2.text_input("Nama lengkap").strip()
        if st.form_submit_button("Tambah anggota", type="primary"):
            if not nim or not nama:
                st.error("NIM dan nama wajib diisi.")
            elif nim in nama_per_nim:
                st.error("NIM sudah terdaftar.")
            else:
                st.session_state.anggota.append({"nim": nim, "nama": nama})
                beres(f"{nama} ditambahkan.")

    if st.session_state.anggota:
        st.subheader(f"{len(st.session_state.anggota)} anggota terdaftar")
        tabel(st.session_state.anggota, {"nim": "NIM", "nama": "Nama"})
    else:
        st.info("Belum ada anggota.")

# ----------------------------------------------------------------------- iuran
elif menu == "🧾 Iuran":
    st.header("Iuran Anggota")
    if not st.session_state.anggota:
        st.info("Tambahkan anggota dulu di menu Anggota.")
        st.stop()

    tab_bayar, tab_verif, tab_status = st.tabs(
        ["1. Catat pembayaran", f"2. Verifikasi ({len(menunggu)})", "3. Status iuran"]
    )

    with tab_bayar:
        with st.form("form_bayar", clear_on_submit=True):
            nim_bayar = st.selectbox(
                "Anggota",
                list(nama_per_nim),
                format_func=lambda n: f"{nama_per_nim[n]} ({n})",
            )
            k1, k2 = st.columns(2)
            tgl_bayar = k1.date_input("Tanggal bayar", date.today())
            jumlah = k2.number_input("Jumlah (Rp)", min_value=0, step=5000)
            if st.form_submit_button("Kirim pembayaran", type="primary"):
                if jumlah <= 0:
                    st.error("Jumlah harus lebih dari Rp0.")
                else:
                    st.session_state.pembayaran.append({
                        "id": len(st.session_state.pembayaran) + 1,
                        "nim": nim_bayar,
                        "tanggal": tgl_bayar.isoformat(),
                        "nominal": jumlah,
                        "status": "menunggu",
                    })
                    beres("Pembayaran dicatat. Lanjut ke tab Verifikasi.")

    with tab_verif:
        st.caption("Bendahara memeriksa pembayaran. Yang disetujui otomatis masuk kas.")
        if not menunggu:
            st.info("Tidak ada pembayaran yang menunggu.")
        for p in menunggu:
            with st.container(border=True):
                k1, k2, k3 = st.columns([4, 1, 1])
                k1.markdown(
                    f"**{nama_per_nim.get(p['nim'], p['nim'])}**: "
                    f"{rupiah(p['nominal'])} pada {p['tanggal']}"
                )
                for kolom, label, status in (
                    (k2, "✅ Setujui", "terverifikasi"),
                    (k3, "❌ Tolak", "ditolak"),
                ):
                    if kolom.button(label, key=f"{status}_{p['id']}"):
                        verifikasi_pembayaran(st.session_state.pembayaran, p["id"], status)
                        beres(f"Pembayaran {status}.")

    with tab_status:
        k1, k2 = st.columns(2)
        target = k1.number_input(
            "Iuran per periode (Rp)", min_value=0, step=5000, value=20000, key="target"
        )
        periode = k2.number_input("Jumlah periode", min_value=1, step=1, key="periode")
        rekap = cek_status_iuran(
            st.session_state.anggota, st.session_state.pembayaran, target, periode
        )
        st.progress(
            rekap["persentase_kepatuhan"] / 100,
            text=f"Kepatuhan {rekap['persentase_kepatuhan']}% "
            f"({rekap['jumlah_lunas']} lunas, {rekap['jumlah_menunggak']} menunggak)",
        )
        baris = [
            {**r, "status": "✅ Lunas" if r["status"] == "Lunas" else "⏳ Menunggak"}
            for r in rekap["rekap_anggota"]
        ]
        tabel(
            baris,
            {"nim": "NIM", "nama": "Nama", "total_dibayar": "Dibayar",
             "tunggakan": "Tunggakan", "status": "Status"},
            ["total_dibayar", "tunggakan"],
        )

# --------------------------------------------------------------------- laporan
else:
    st.header("Laporan Kas")
    if not data:
        st.info("Belum ada transaksi.")
        st.stop()

    k1, k2 = st.columns(2)
    mulai = k1.date_input("Dari tanggal", date.fromisoformat(data[0]["tanggal"]))
    akhir = k2.date_input("Sampai tanggal", date.fromisoformat(data[-1]["tanggal"]))
    if mulai > akhir:
        st.error("Tanggal awal tidak boleh setelah tanggal akhir.")
        st.stop()

    # Saldo dihitung dari seluruh data dulu, baru disaring per tanggal
    hasil = filter_transaksi_tanggal(
        hitung_saldo_kumulatif_rekursif(data), mulai.isoformat(), akhir.isoformat()
    )
    if not hasil:
        st.info("Tidak ada transaksi pada rentang tanggal ini.")
        st.stop()

    periode_ini = hitung_saldo(hasil)
    k1, k2, k3 = st.columns(3)
    k1.metric("Pemasukan periode ini", rupiah(periode_ini["total_pemasukan"]), border=True)
    k2.metric("Pengeluaran periode ini", rupiah(periode_ini["total_pengeluaran"]), border=True)
    k3.metric("Saldo di akhir periode", rupiah(hasil[-1]["saldo_kumulatif"]), border=True)

    tabel(
        hasil,
        {"tanggal": "Tanggal", "jenis": "Jenis", "keterangan": "Keterangan",
         "nominal": "Nominal", "saldo_kumulatif": "Saldo"},
        ["nominal", "saldo_kumulatif"],
    )
    st.download_button(
        "⬇️ Unduh laporan (CSV)",
        pd.DataFrame(hasil).to_csv(index=False),
        "laporan_kas.csv",
        "text/csv",
        type="primary",
    )
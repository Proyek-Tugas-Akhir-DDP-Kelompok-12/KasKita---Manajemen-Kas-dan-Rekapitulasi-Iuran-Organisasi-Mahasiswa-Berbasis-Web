# uji_logika.py - pengujian otomatis logika KasKita
# Taruh satu folder dengan logika.py, lalu jalankan: python uji_logika.py -v
import unittest

from logika import (
    Pemasukan, Pengeluaran, cek_status_iuran, filter_transaksi_tanggal,
    hitung_saldo, hitung_saldo_kumulatif_rekursif, verifikasi_pembayaran,
)


class UjiKasKita(unittest.TestCase):
    def setUp(self):
        self.data = [
            Pemasukan("2026-12-01", 500000, "Dana awal").to_dict(),
            Pengeluaran("2026-12-02", 150000, "Alat tulis").to_dict(),
        ]

    def test_01_saldo(self):
        self.assertEqual(hitung_saldo(self.data)["saldo_akhir"], 350000)

    def test_02_saldo_rekursif(self):
        hasil = hitung_saldo_kumulatif_rekursif(self.data)
        self.assertEqual([h["saldo_kumulatif"] for h in hasil], [500000, 350000])

    def test_03_nominal_nol_ditolak(self):
        with self.assertRaises(ValueError):
            Pemasukan("2026-12-01", 0, "Salah")

    def test_04_verifikasi_pembayaran(self):
        bayar = [{"id": 1, "status": "menunggu"}]
        self.assertTrue(verifikasi_pembayaran(bayar, 1, "terverifikasi"))
        self.assertEqual(bayar[0]["status"], "terverifikasi")

    def test_05_status_iuran(self):
        anggota = [{"nim": "001", "nama": "Andi"}, {"nim": "002", "nama": "Budi"}]
        bayar = [
            {"nim": "001", "nominal": 20000, "status": "terverifikasi"},
            {"nim": "002", "nominal": 20000, "status": "menunggu"},
        ]
        rekap = cek_status_iuran(anggota, bayar, 20000)
        self.assertEqual([r["status"] for r in rekap["rekap_anggota"]], ["Lunas", "Menunggak"])
        self.assertEqual(rekap["persentase_kepatuhan"], 50.0)

    def test_06_filter_tanggal(self):
        hasil = filter_transaksi_tanggal(self.data, "2026-12-02", "2026-12-31")
        self.assertEqual(len(hasil), 1)


if __name__ == "__main__":
    unittest.main()

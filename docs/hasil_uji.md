# Hasil Uji Agent Logistik

Tanggal: 2026-12-21
Urutan model: nvidia/nemotron-3.5-lightning:free, ollama:qwen3:4b

| Skenario | Pengiriman ditangani | Notifikasi | Tiba sebelum batas waktu | Panggilan tool | Waktu agent (dtk) | Estimasi waktu manual (mnt) | Kejadian ditutup |
|---|---|---|---|---|---|---|---|
| jalan_tutup | 3 | 3 | 3/3 | 10 | 33 | 30 | ya |
| truk_rusak | 1 | 1 | 1/1 | 7 | 20 | 10 | ya |

## Catatan
- Estimasi waktu manual = jumlah pengiriman x 10 menit (asumsi, bukan hasil pengukuran).
- Waktu agent bergantung pada jaringan dan model yang menjawab.
- Data pengiriman adalah simulasi.

## Urutan tool per skenario
- jalan_tutup: daftar_kejadian_baru > cek_status_pengiriman > cek_status_pengiriman > cek_status_pengiriman > cari_rute_alternatif > cari_rute_alternatif > kirim_notifikasi > kirim_notifikasi > kirim_notifikasi > selesaikan_kejadian
- truk_rusak: daftar_kejadian_baru > cek_status_pengiriman > truk_tersedia > cari_rute_alternatif > alokasi_ulang_truk > kirim_notifikasi > selesaikan_kejadian

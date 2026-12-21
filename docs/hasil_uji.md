# Hasil Uji Agent Logistik

Tanggal: 2026-12-20
Urutan model: nvidia/nemotron-3.5-lightning:free, ollama:qwen3:4b

| Skenario | Pengiriman ditangani | Notifikasi | Tiba sebelum batas waktu | Panggilan tool | Waktu agent (dtk) | Estimasi waktu manual (mnt) | Kejadian ditutup |
|---|---|---|---|---|---|---|---|
| jalan_tutup | 0 | 0 | n/a | 0 | 611 | 0 | tidak |
| truk_rusak | 0 | 0 | n/a | 0 | 603 | 0 | tidak |

## Catatan
- Estimasi waktu manual = jumlah pengiriman x 10 menit (asumsi, bukan hasil pengukuran).
- Waktu agent bergantung pada jaringan dan model yang menjawab.
- Data pengiriman adalah simulasi.

## Urutan tool per skenario
- jalan_tutup: 
  - Galat: Semua model gagal: nvidia/nemotron-3.5-lightning:free: RateLimitError; ollama:qwen3:4b: APITimeoutError
- truk_rusak: 
  - Galat: Semua model gagal: nvidia/nemotron-3.5-lightning:free: RateLimitError; ollama:qwen3:4b: APITimeoutError

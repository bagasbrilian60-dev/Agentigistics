# Arsitektur Agent Logistik

## Ringkasan
Agent logistik menerima peringatan gangguan pengiriman, menalar dengan model
bahasa, memanggil tools untuk membaca data dan bertindak, lalu mencatat setiap
keputusan sehingga bisa diaudit.

English summary: an autonomous logistics agent receives a disruption alert,
reasons with an LLM, calls tools to read data and take action (reroute,
reassign trucks, notify customers), and logs every decision for auditing.

## Diagram

```mermaid
flowchart TD
    A["Peringatan gangguan (jalan tutup / truk rusak)"] --> B["Agent: model bahasa menalar"]
    B -->|"memilih tool"| C["Tools"]
    C --> D[("Database SQLite")]
    C -->|"hasil"| B
    C --> E["Aksi: rute alternatif, alokasi truk, notifikasi"]
    B --> F["Log keputusan (JSONL)"]
    F --> G["Dashboard Streamlit"]
    B --> H["Rantai model: Nemotron gratis, GLM berbayar, Ollama lokal"]
```

## Komponen
| Komponen | Folder | Fungsi |
|---|---|---|
| Data simulasi | data/ | Kota, rute, truk, pengiriman, dan skenario gangguan |
| Tools | tools/ | Fungsi yang boleh dipanggil agent: cek status, cari rute, alokasi truk, notifikasi, tutup kejadian |
| Agent | agent/ | Loop penalaran, prompt sistem, pembungkus model dengan fallback, pencatatan |
| Aplikasi | app/ | Dashboard Streamlit, metrik dampak, API FastAPI |
| Tes | tests/ | Tes tools, tes loop dengan model palsu, tes live ujung ke ujung |

## Alur satu kejadian
1. Sistem memicu peringatan, misalnya jalan Bekasi-Bandung ditutup.
2. Agent memanggil daftar_kejadian_baru untuk mengetahui kejadian dan nomornya.
3. Untuk setiap pengiriman terdampak, agent memanggil cek_status_pengiriman
   (nama pelanggan, asal, tujuan, berat, batas waktu).
4. Jalan ditutup: agent memanggil cari_rute_alternatif. Truk rusak: agent
   memanggil truk_tersedia lalu alokasi_ulang_truk.
5. Agent memanggil kirim_notifikasi ke pelanggan dengan rute atau truk baru.
6. Setelah semua tertangani, agent memanggil selesaikan_kejadian dan menulis
   ringkasan.
7. Setiap langkah tercatat di data/agent_log.jsonl dan tampil di dashboard.

## Keputusan desain
- Model bahasa hanya memutuskan tool mana yang dipanggil. Perhitungan rute dan
  validasi kapasitas truk dikerjakan tools yang deterministik dan teruji, jadi
  keputusan tidak bergantung pada tebakan model.
- Agent tidak menyimpan data pelanggan di kode. Semua data dibaca dari sistem
  lewat tools, sehingga bisa disambungkan ke TMS atau ERP perusahaan lain.
- Kalau tool menolak argumen, pesan error menyebut parameter yang benar dan
  agent memperbaiki panggilannya sendiri.
- Rantai model (MODEL_CHAIN di .env) berpindah otomatis kalau model utama gagal,
  kena batas, atau terlalu lambat.
- Setiap keputusan dicatat sehingga bisa diaudit dan diputar ulang.

## Batasan saat ini
- Data pengiriman, armada, dan rute adalah simulasi enam kota.
- Notifikasi disimulasikan ke file log. Versi produksi memakai WhatsApp
  Business API atau email.
- Model gratis dibatasi jumlah permintaan per hari dan per menit.

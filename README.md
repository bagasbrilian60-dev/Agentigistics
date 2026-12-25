# Agent Logistik

AI agent yang mendeteksi gangguan pengiriman (jalan ditutup, truk rusak),
menalar situasinya, lalu bertindak sendiri: mencari rute alternatif,
mengalokasikan ulang armada, dan memberi tahu pelanggan.

Dibuat untuk **Create AI Agents Championship (Dubai)**, kategori **Business**.

**Demo langsung:** https://agentigistics.streamlit.app/?lang=en

> Catatan untuk pengunjung: mode **Live** dinonaktifkan di versi publik karena
> memakai kuota model dan mengubah data bersama. Gunakan tombol
> **"Putar ulang log terakhir"** (Replay) untuk melihat agent bekerja. Replay
> memutar log nyata dari satu kali jalan agent, jadi hasilnya selalu sama.

## Cara kerja

1. **Deteksi.** Agent menerima kejadian gangguan (misalnya jalan ditutup atau truk rusak).
2. **Penalaran.** Model bernalar langkah demi langkah dan memutuskan tool apa yang dipanggil.
3. **Tindakan.** Agent memanggil tool: mencari rute alternatif, mengalokasikan ulang truk, dan mengirim notifikasi pelanggan.
4. **Hasil.** Dashboard menampilkan ringkasan dampak, penalaran agent, jaringan rute, data, dan log notifikasi.

## Dashboard

- **Ringkasan:** dampak dari keputusan agent.
- **Penalaran agent:** langkah dan pemanggilan tool secara berurutan.
- **Jaringan rute:** peta rute alternatif.
- **Data:** tabel data dan log notifikasi.
- **Live / Replay:** Live menjalankan agent sungguhan. Replay memutar log terakhir tanpa memanggil model.

## Teknologi

Python, Streamlit, Plotly, SQLite, pytest. Model: OpenRouter
(`nvidia/nemotron-3.5-lightning:free`) dengan Ollama (`qwen3:4b`) sebagai
cadangan lokal, diatur lewat `MODEL_CHAIN`.

## Cara menjalankan di komputer sendiri

Siapkan lingkungan:

    python -m venv .venv
    source .venv/Scripts/activate
    pip install -r requirements.txt
    ollama pull qwen3:4b

Salin `.streamlit/secrets.toml.example` atau buat file `.env` berisi
`OPENROUTER_API_KEY` dan `MODEL_CHAIN`. Jangan pernah meng-commit file rahasia.

Jalankan tes tools:

    python -m pytest tests/test_tools.py -v

Jalankan demo agent di terminal:

    python -m agent.run_demo jalan_tutup

Jalankan dashboard:

    streamlit run app/dashboard.py

Untuk menyalakan mode Live di dashboard, atur `LIVE_AKTIF=true`
(lewat Secrets atau variabel lingkungan). Batas penggunaan Live bisa diubah
dengan `LIVE_MAKS_PER_SESI`, `LIVE_JEDA_DETIK`, dan `LIVE_MAKS_GLOBAL_PER_HARI`.

## Kontak

Terbuka untuk kerja sama pengembangan proyek berikutnya.

- Email: agentigistik@gmail.com
- LinkedIn: Agentigistics

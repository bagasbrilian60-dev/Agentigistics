# Agent Logistik

AI agent yang mendeteksi gangguan pengiriman (jalan ditutup, truk rusak),
menalar, lalu bertindak: mencari rute alternatif, mengalokasikan ulang
armada, dan memberi tahu pelanggan.

Dibuat untuk Create AI Agents Championship (Dubai), kategori Business.

## Teknologi
Python, Ollama (qwen3:4b), SQLite, pytest.

## Cara menjalankan
Siapkan lingkungan:

    python -m venv .venv
    source .venv/Scripts/activate
    pip install -r requirements.txt
    ollama pull qwen3:4b

Jalankan tes tools:

    python -m pytest tests/test_tools.py -v

Jalankan demo agent:

    python -m agent.run_demo jalan_tutup
    python -m agent.run_demo truk_rusak

## Struktur
- data/   : generator data simulasi dan skenario gangguan
- tools/  : fungsi yang dipanggil agent
- agent/  : loop penalaran, prompt, dan pencatatan keputusan
- tests/  : pengujian

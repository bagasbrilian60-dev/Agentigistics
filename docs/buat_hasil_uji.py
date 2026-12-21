"""Menjalankan kedua skenario dan menulis docs/hasil_uji.md dari hasil nyata."""
import shutil
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent import llm, logger  # noqa: E402
from agent.loop import jalankan_agent  # noqa: E402
from app.metrics import baca_log, hitung_dampak  # noqa: E402
from data.generator import buat_data  # noqa: E402
from data.scenarios import apply_scenario  # noqa: E402
from tools._db import query  # noqa: E402

DOCS = Path(__file__).resolve().parent
NOTIF_LOG = ROOT / "data" / "notifikasi.log"
SKENARIO = ["jalan_tutup", "truk_rusak"]
MENIT_MANUAL = 10

baris = []
for nama in SKENARIO:
    print(f"\n=== Skenario: {nama} ===", flush=True)
    logger.LOG.unlink(missing_ok=True)
    NOTIF_LOG.unlink(missing_ok=True)
    buat_data()
    kejadian = apply_scenario(nama)
    mulai = time.time()
    galat = ""
    try:
        jalankan_agent("PERINGATAN OTOMATIS: " + kejadian["deskripsi"] +
                       ". Tangani semua pengiriman terdampak sampai tuntas.")
    except Exception as e:
        galat = str(e)
    detik = time.time() - mulai
    entri = baca_log()
    if entri:
        shutil.copy(logger.LOG, DOCS / f"log_{nama}.jsonl")
    d = hitung_dampak(entri, detik, MENIT_MANUAL)
    status = query("SELECT status FROM kejadian ORDER BY id DESC LIMIT 1")
    ditutup = "ya" if status and status[0]["status"] == "selesai" else "tidak"
    urutan = [e["tool"] for e in entri if e["jenis"] == "tool_call"]
    tepat = (f"{d['tepat_waktu']}/{d['total_rute']}"
             if d["total_rute"] else "n/a")
    baris.append((nama, d, tepat, len(urutan), ditutup, urutan, galat))

teks = [
    "# Hasil Uji Agent Logistik",
    "",
    f"Tanggal: {date.today().isoformat()}",
    f"Urutan model: {', '.join(llm.RANTAI)}",
    "",
    "| Skenario | Pengiriman ditangani | Notifikasi | Tiba sebelum batas waktu "
    "| Panggilan tool | Waktu agent (dtk) | Estimasi waktu manual (mnt) "
    "| Kejadian ditutup |",
    "|---|---|---|---|---|---|---|---|",
]
for nama, d, tepat, n, ditutup, urutan, galat in baris:
    teks.append(
        f"| {nama} | {d['pengiriman_diperiksa']} | {d['notifikasi']} | {tepat} "
        f"| {n} | {d['detik_agent']:.0f} | {d['manual_menit']} | {ditutup} |")
teks += [
    "",
    "## Catatan",
    f"- Estimasi waktu manual = jumlah pengiriman x {MENIT_MANUAL} menit "
    "(asumsi, bukan hasil pengukuran).",
    "- Waktu agent bergantung pada jaringan dan model yang menjawab.",
    "- Data pengiriman adalah simulasi.",
    "",
    "## Urutan tool per skenario",
]
for nama, d, tepat, n, ditutup, urutan, galat in baris:
    teks.append(f"- {nama}: " + " > ".join(urutan))
    if galat:
        teks.append(f"  - Galat: {galat}")
(DOCS / "hasil_uji.md").write_text("\n".join(teks) + "\n", encoding="utf-8")
print("\nSelesai: docs/hasil_uji.md")

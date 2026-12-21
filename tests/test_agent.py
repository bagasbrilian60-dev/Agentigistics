import json
import os
from types import SimpleNamespace as NS

import pytest

from agent import llm, logger, loop
from agent.loop import jalankan_agent
from data.generator import buat_data
from data.scenarios import apply_scenario
from tools import notify
from tools._db import query

live = pytest.mark.skipif(
    not os.getenv("RUN_LIVE"),
    reason="Tes live memakai kuota model. Aktifkan dengan RUN_LIVE=1")

TUGAS = "PERINGATAN OTOMATIS: gangguan baru. Tangani semua pengiriman terdampak sampai tuntas."


@pytest.fixture(autouse=True)
def siapkan(tmp_path, monkeypatch):
    buat_data()
    monkeypatch.setattr(logger, "LOG", tmp_path / "agent_log.jsonl")
    monkeypatch.setattr(notify, "LOG", tmp_path / "notifikasi.log")
    monkeypatch.setattr(logger, "HOOK", None)


def panggilan(nama, args, id="c1"):
    return NS(id=id, function=NS(name=nama, arguments=json.dumps(args)))


def pesan(content="", tool_calls=None):
    return NS(content=content, tool_calls=tool_calls or [])


def model_palsu(urutan):
    giliran = iter(urutan)
    return lambda messages, tools=None: next(giliran)


def baca_log(tmp_path):
    with open(tmp_path / "agent_log.jsonl", encoding="utf-8") as f:
        return [json.loads(b) for b in f if b.strip()]


def test_loop_memanggil_tool_lalu_menjawab(tmp_path, monkeypatch):
    monkeypatch.setattr(llm, "chat", model_palsu([
        pesan(tool_calls=[panggilan("cek_status_pengiriman",
                                    {"pengiriman_id": "SH-001"})]),
        pesan(content="selesai"),
    ]))
    assert jalankan_agent(TUGAS) == "selesai"
    entri = baca_log(tmp_path)
    assert entri[0]["tool"] == "cek_status_pengiriman"
    assert entri[0]["hasil"]["pelanggan"] == "PT Maju Jaya"


def test_loop_pulih_dari_argumen_salah(tmp_path, monkeypatch):
    monkeypatch.setattr(llm, "chat", model_palsu([
        pesan(tool_calls=[panggilan("cek_status_pengiriman",
                                    {"nomor_pengiriman": "SH-001"})]),
        pesan(tool_calls=[panggilan("cek_status_pengiriman",
                                    {"pengiriman_id": "SH-001"})]),
        pesan(content="selesai"),
    ]))
    assert jalankan_agent(TUGAS) == "selesai"
    entri = baca_log(tmp_path)
    assert "pengiriman_id" in entri[0]["hasil"]["parameter_yang_benar"]
    assert entri[1]["hasil"]["ditemukan"] is True


def test_loop_berhenti_di_batas_langkah(monkeypatch):
    monkeypatch.setattr(loop, "MAKS_LANGKAH", 3)
    monkeypatch.setattr(
        llm, "chat",
        lambda messages, tools=None: pesan(
            tool_calls=[panggilan("daftar_kejadian_baru", {})]))
    assert jalankan_agent(TUGAS).startswith("Berhenti")


@live
def test_live_jalan_tutup(tmp_path):
    kejadian = apply_scenario("jalan_tutup")
    jalankan_agent("PERINGATAN OTOMATIS: " + kejadian["deskripsi"] +
                   ". Tangani semua pengiriman terdampak sampai tuntas.")
    teks = (tmp_path / "notifikasi.log").read_text(encoding="utf-8")
    for nama in ("PT Maju Jaya", "CV Sinar Abadi", "Toko Berkah"):
        assert nama in teks
    status = query("SELECT status FROM kejadian WHERE id=1")[0]["status"]
    assert status == "selesai"


@live
def test_live_truk_rusak(tmp_path):
    kejadian = apply_scenario("truk_rusak")
    jalankan_agent("PERINGATAN OTOMATIS: " + kejadian["deskripsi"] +
                   ". Tangani semua pengiriman terdampak sampai tuntas.")
    p = query("SELECT truk_id, status FROM pengiriman WHERE id='SH-001'")[0]
    assert p["truk_id"] != "T-01"
    assert p["status"] == "dialihkan"
    status = query("SELECT status FROM kejadian WHERE id=1")[0]["status"]
    assert status == "selesai"

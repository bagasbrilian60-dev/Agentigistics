import pytest

from data.generator import buat_data
from data.scenarios import apply_scenario
from tools.status import cek_status_pengiriman, daftar_kejadian_baru
from tools.routing import cari_rute_alternatif
from tools.fleet import truk_tersedia, alokasi_ulang_truk
from tools.notify import kirim_notifikasi


@pytest.fixture(autouse=True)
def db_bersih():
    buat_data()


def test_status_pengiriman():
    assert cek_status_pengiriman("SH-001")["status"] == "dalam_perjalanan"
    assert cek_status_pengiriman("XXX")["ditemukan"] is False


def test_kejadian_muncul_setelah_skenario():
    assert daftar_kejadian_baru() == []
    apply_scenario("jalan_tutup")
    assert len(daftar_kejadian_baru()) == 1


def test_rute_normal_dan_saat_jalan_tutup():
    assert cari_rute_alternatif("Bekasi", "Bandung")["jalur"] == [
        "Bekasi", "Bandung"]
    apply_scenario("jalan_tutup")
    r = cari_rute_alternatif("Bekasi", "Bandung")
    assert r["jalur"] == ["Bekasi", "Jakarta", "Bogor", "Bandung"]
    assert r["waktu_jam"] == 5.1


def test_truk_tersedia():
    ids = [t["id"] for t in truk_tersedia("Bekasi")]
    assert "T-04" in ids
    assert truk_tersedia("Jakarta") == []


def test_alokasi_berhasil_dan_gagal():
    assert alokasi_ulang_truk("SH-001", "T-04")["berhasil"] is True
    assert cek_status_pengiriman("SH-001")["truk_id"] == "T-04"


def test_alokasi_gagal_kapasitas():
    assert alokasi_ulang_truk("SH-002", "T-04")["berhasil"] is False


def test_notifikasi():
    assert kirim_notifikasi("PT Maju Jaya", "Pengiriman dialihkan")["terkirim"]

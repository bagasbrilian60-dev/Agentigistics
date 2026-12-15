from .status import (cek_status_pengiriman, daftar_kejadian_baru,
                     selesaikan_kejadian)
from .routing import cari_rute_alternatif
from .fleet import truk_tersedia, alokasi_ulang_truk
from .notify import kirim_notifikasi

SEMUA_TOOLS = [
    cek_status_pengiriman, daftar_kejadian_baru, selesaikan_kejadian,
    cari_rute_alternatif, truk_tersedia, alokasi_ulang_truk,
    kirim_notifikasi,
]
TOOLS_BY_NAME = {f.__name__: f for f in SEMUA_TOOLS}

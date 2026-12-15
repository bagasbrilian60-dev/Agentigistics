from ._db import query, execute


def cek_status_pengiriman(pengiriman_id: str) -> dict:
    """Cek status satu pengiriman.

    Args:
        pengiriman_id: ID pengiriman, contoh SH-001.
    """
    hasil = query("SELECT * FROM pengiriman WHERE id=?", (pengiriman_id,))
    if not hasil:
        return {"ditemukan": False, "pesan": f"{pengiriman_id} tidak ada"}
    return {"ditemukan": True, **hasil[0]}


def daftar_kejadian_baru() -> list:
    """Lihat semua kejadian gangguan yang belum ditangani."""
    return query("SELECT * FROM kejadian WHERE status='baru'")


def selesaikan_kejadian(kejadian_id: int, catatan: str) -> dict:
    """Tandai kejadian sebagai selesai ditangani.

    Args:
        kejadian_id: Nomor kejadian.
        catatan: Ringkasan tindakan yang diambil.
    """
    execute("UPDATE kejadian SET status='selesai' WHERE id=?", (kejadian_id,))
    return {"berhasil": True, "kejadian_id": kejadian_id, "catatan": catatan}

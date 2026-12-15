from ._db import get_conn, query


def truk_tersedia(lokasi: str = "", min_kapasitas_kg: int = 0) -> list:
    """Daftar truk yang berstatus tersedia.

    Args:
        lokasi: Filter kota (kosongkan untuk semua kota).
        min_kapasitas_kg: Kapasitas minimal dalam kg.
    """
    sql = "SELECT * FROM truk WHERE status='tersedia' AND kapasitas_kg>=?"
    params = [min_kapasitas_kg]
    if lokasi:
        sql += " AND lokasi=?"
        params.append(lokasi)
    return query(sql, params)


def alokasi_ulang_truk(pengiriman_id: str, truk_id: str) -> dict:
    """Pindahkan sebuah pengiriman ke truk lain yang tersedia.

    Args:
        pengiriman_id: ID pengiriman, contoh SH-001.
        truk_id: ID truk pengganti, contoh T-04.
    """
    conn = get_conn()
    try:
        p = conn.execute("SELECT * FROM pengiriman WHERE id=?",
                         (pengiriman_id,)).fetchone()
        t = conn.execute("SELECT * FROM truk WHERE id=?",
                         (truk_id,)).fetchone()
        if p is None or t is None:
            return {"berhasil": False,
                    "alasan": "Pengiriman atau truk tidak ditemukan"}
        if t["status"] != "tersedia":
            return {"berhasil": False,
                    "alasan": f"Truk {truk_id} berstatus {t['status']}"}
        if t["kapasitas_kg"] < p["berat_kg"]:
            return {"berhasil": False,
                    "alasan": f"Kapasitas {truk_id} {t['kapasitas_kg']} kg "
                              f"kurang dari muatan {p['berat_kg']} kg"}
        if p["truk_id"]:
            conn.execute(
                "UPDATE truk SET muatan_kg=0, status=CASE WHEN status='rusak' "
                "THEN 'rusak' ELSE 'tersedia' END WHERE id=?", (p["truk_id"],))
        conn.execute(
            "UPDATE truk SET muatan_kg=?, status='dalam_perjalanan' WHERE id=?",
            (p["berat_kg"], truk_id))
        conn.execute(
            "UPDATE pengiriman SET truk_id=?, status='dialihkan' WHERE id=?",
            (truk_id, pengiriman_id))
        conn.commit()
        return {"berhasil": True, "pengiriman_id": pengiriman_id,
                "truk_baru": truk_id}
    finally:
        conn.close()

"""Skenario gangguan untuk demo. Contoh: python data/scenarios.py jalan_tutup"""
import json
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).parent / "logistik.db"


def jalan_tutup(conn, asal="Bekasi", tujuan="Bandung"):
    conn.execute(
        "UPDATE rute SET status='tutup' "
        "WHERE (asal=? AND tujuan=?) OR (asal=? AND tujuan=?)",
        (asal, tujuan, tujuan, asal),
    )
    terdampak = [
        r[0] for r in conn.execute(
            "SELECT id FROM pengiriman "
            "WHERE status='dalam_perjalanan' AND tujuan=?", (tujuan,)
        )
    ]
    deskripsi = (f"Jalan {asal}-{tujuan} ditutup karena banjir. "
                 f"Pengiriman terdampak: {', '.join(terdampak)}")
    conn.execute("INSERT INTO kejadian (jenis, deskripsi) VALUES (?,?)",
                 ("jalan_tutup", deskripsi))
    return {"jenis": "jalan_tutup", "deskripsi": deskripsi,
            "pengiriman_terdampak": terdampak}


def truk_rusak(conn, truk_id="T-01"):
    conn.execute("UPDATE truk SET status='rusak' WHERE id=?", (truk_id,))
    terdampak = [
        r[0] for r in conn.execute(
            "SELECT id FROM pengiriman WHERE truk_id=? "
            "AND status='dalam_perjalanan'", (truk_id,)
        )
    ]
    deskripsi = (f"Truk {truk_id} mogok di jalan. "
                 f"Pengiriman terdampak: {', '.join(terdampak) or '-'}")
    conn.execute("INSERT INTO kejadian (jenis, deskripsi) VALUES (?,?)",
                 ("truk_rusak", deskripsi))
    return {"jenis": "truk_rusak", "deskripsi": deskripsi,
            "pengiriman_terdampak": terdampak}


SCENARIOS = {"jalan_tutup": jalan_tutup, "truk_rusak": truk_rusak}


def apply_scenario(nama):
    if nama not in SCENARIOS:
        raise ValueError(f"Skenario tidak dikenal: {nama}")
    conn = sqlite3.connect(DB_PATH)
    hasil = SCENARIOS[nama](conn)
    conn.commit()
    conn.close()
    return hasil


if __name__ == "__main__":
    nama = sys.argv[1] if len(sys.argv) > 1 else "jalan_tutup"
    print(json.dumps(apply_scenario(nama), ensure_ascii=False, indent=2))
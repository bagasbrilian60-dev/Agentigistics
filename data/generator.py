"""Membuat database simulasi logistik: data/logistik.db"""
import random
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "logistik.db"

LOKASI = [
    ("Jakarta", -6.2088, 106.8456),
    ("Bekasi", -6.2383, 106.9756),
    ("Bogor", -6.5950, 106.8166),
    ("Bandung", -6.9175, 107.6191),
    ("Cirebon", -6.7320, 108.5523),
    ("Semarang", -6.9667, 110.4167),
]

# (asal, tujuan, jarak_km, waktu_jam)
RUTE = [
    ("Jakarta", "Bekasi", 20, 0.6),
    ("Jakarta", "Bogor", 60, 1.5),
    ("Bekasi", "Bandung", 150, 3.0),
    ("Bogor", "Bandung", 120, 3.0),
    ("Bekasi", "Cirebon", 210, 3.5),
    ("Bandung", "Cirebon", 130, 3.0),
    ("Cirebon", "Semarang", 250, 5.0),
]

PELANGGAN = ["PT Maju Jaya", "CV Sinar Abadi", "Toko Berkah",
             "PT Nusantara Retail", "UD Sumber Rezeki", "PT Cahaya Mandiri"]

SKEMA = """
DROP TABLE IF EXISTS lokasi;
DROP TABLE IF EXISTS rute;
DROP TABLE IF EXISTS truk;
DROP TABLE IF EXISTS pengiriman;
DROP TABLE IF EXISTS kejadian;

CREATE TABLE lokasi (nama TEXT PRIMARY KEY, lat REAL, lon REAL);
CREATE TABLE rute (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asal TEXT, tujuan TEXT, jarak_km REAL, waktu_jam REAL,
    status TEXT DEFAULT 'normal'
);
CREATE TABLE truk (
    id TEXT PRIMARY KEY, plat TEXT, kapasitas_kg INTEGER,
    muatan_kg INTEGER DEFAULT 0, lokasi TEXT, status TEXT
);
CREATE TABLE pengiriman (
    id TEXT PRIMARY KEY, asal TEXT, tujuan TEXT, berat_kg INTEGER,
    pelanggan TEXT, batas_waktu_jam INTEGER, status TEXT, truk_id TEXT
);
CREATE TABLE kejadian (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    jenis TEXT, deskripsi TEXT, status TEXT DEFAULT 'baru'
);
"""


def buat_data():
    random.seed(42)  # supaya hasilnya selalu sama
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SKEMA)

    conn.executemany("INSERT INTO lokasi VALUES (?,?,?)", LOKASI)
    conn.executemany(
        "INSERT INTO rute (asal, tujuan, jarak_km, waktu_jam) VALUES (?,?,?,?)",
        RUTE,
    )

    # 8 truk: (id, kapasitas, lokasi awal)
    truk = [
        ("T-01", 4000, "Jakarta"), ("T-02", 4000, "Jakarta"),
        ("T-03", 8000, "Bekasi"), ("T-04", 2000, "Bekasi"),
        ("T-05", 4000, "Bogor"), ("T-06", 8000, "Bandung"),
        ("T-07", 2000, "Cirebon"), ("T-08", 4000, "Semarang"),
    ]
    for i, (tid, kap, lok) in enumerate(truk, start=1):
        conn.execute(
            "INSERT INTO truk VALUES (?,?,?,?,?,?)",
            (tid, f"B {1000 + i * 37} KL", kap, 0, lok, "tersedia"),
        )

    # 3 pengiriman demo yang sedang di jalan menuju Bandung
    demo = [
        ("SH-001", "Jakarta", "Bandung", 1800, "PT Maju Jaya", 12, "T-01"),
        ("SH-002", "Bekasi", "Bandung", 3500, "CV Sinar Abadi", 10, "T-03"),
        ("SH-003", "Jakarta", "Bandung", 900, "Toko Berkah", 14, "T-02"),
    ]
    for sid, asal, tujuan, berat, plg, batas, tid in demo:
        conn.execute(
            "INSERT INTO pengiriman VALUES (?,?,?,?,?,?,?,?)",
            (sid, asal, tujuan, berat, plg, batas, "dalam_perjalanan", tid),
        )
        conn.execute(
            "UPDATE truk SET muatan_kg=?, status='dalam_perjalanan' WHERE id=?",
            (berat, tid),
        )

    # 9 pengiriman acak yang menunggu truk
    nama_lokasi = [l[0] for l in LOKASI]
    for n in range(4, 13):
        asal, tujuan = random.sample(nama_lokasi, 2)
        berat = random.randint(3, 30) * 100
        conn.execute(
            "INSERT INTO pengiriman VALUES (?,?,?,?,?,?,?,?)",
            (f"SH-{n:03d}", asal, tujuan, berat,
             random.choice(PELANGGAN), random.randint(6, 48),
             "menunggu", None),
        )

    conn.commit()
    for tabel in ("lokasi", "rute", "truk", "pengiriman", "kejadian"):
        jumlah = conn.execute(f"SELECT COUNT(*) FROM {tabel}").fetchone()[0]
        print(f"{tabel}: {jumlah} baris")
    conn.close()
    print(f"Database dibuat: {DB_PATH}")


if __name__ == "__main__":
    buat_data()
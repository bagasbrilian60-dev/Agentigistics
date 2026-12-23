"""Generate site/data_id.json and site/data_en.json untuk showcase multibahasa."""
import json
import sys
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent.parent / "site"

RUTE = [
    {"asal": "Jakarta", "tujuan": "Bekasi"},
    {"asal": "Jakarta", "tujuan": "Bogor"},
    {"asal": "Jakarta", "tujuan": "Cirebon"},
    {"asal": "Bekasi", "tujuan": "Cirebon"},
    {"asal": "Bogor", "tujuan": "Bandung"},
    {"asal": "Bandung", "tujuan": "Cirebon"},
    {"asal": "Bandung", "tujuan": "Semarang"},
    {"asal": "Cirebon", "tujuan": "Semarang"},
]

LANGKAH_JALAN_TUTUP = [
    {"tool": "daftar_kejadian_baru", "args": {},
     "hasil": {"kejadian": "KJD-001", "jenis": "jalan_tutup", "ruas": "Jakarta-Cirebon"}},
    {"tool": "cek_status_pengiriman", "args": {"kejadian_id": "KJD-001"},
     "hasil": {"terdampak": 4}},
    {"tool": "cari_rute_alternatif", "args": {"asal": "Jakarta", "tujuan": "Cirebon"},
     "hasil": {"jalur": ["Jakarta", "Bogor", "Bandung", "Cirebon"], "tambahan_menit": 95}},
    {"tool": "kirim_notifikasi", "args": {"pelanggan": "semua terdampak", "pesan": "Rute dialihkan"},
     "hasil": {"terkirim": 4}},
    {"tool": "selesaikan_kejadian", "args": {"kejadian_id": "KJD-001"}, "hasil": "selesai"},
]

LANGKAH_TRUK_RUSAK = [
    {"tool": "daftar_kejadian_baru", "args": {},
     "hasil": {"kejadian": "KJD-002", "jenis": "truk_rusak", "truk": "T-07"}},
    {"tool": "cek_status_pengiriman", "args": {"kejadian_id": "KJD-002"},
     "hasil": {"terdampak": 2}},
    {"tool": "truk_tersedia", "args": {"lokasi": "Bandung"},
     "hasil": {"truk": ["T-03", "T-09"]}},
    {"tool": "alokasi_ulang_truk", "args": {"dari": "T-07", "ke": "T-03"},
     "hasil": {"dipindah": 2}},
    {"tool": "kirim_notifikasi", "args": {"pelanggan": "semua terdampak", "pesan": "Muatan dipindah ke truk lain"},
     "hasil": {"terkirim": 2}},
    {"tool": "selesaikan_kejadian", "args": {"kejadian_id": "KJD-002"}, "hasil": "selesai"},
]

DATA_ID = {
    "rute": RUTE,
    "skenario": {
        "jalan_tutup": {
            "tutup": [["Jakarta", "Cirebon"]],
            "jalur": [["Jakarta", "Bogor", "Bandung", "Cirebon"]],
            "langkah": LANGKAH_JALAN_TUTUP,
            "ringkasan": "Ruas Jakarta-Cirebon ditutup. Agent menemukan rute alternatif lewat Bogor dan Bandung, lalu memberi tahu 4 pelanggan.",
            "metrik": {"ditangani": 4, "notifikasi": 4, "tepat": 3, "total_rute": 4, "detik": 42, "manual_menit": 40, "hemat_menit": 39},
        },
        "truk_rusak": {
            "tutup": [],
            "jalur": [["Bandung", "Semarang"]],
            "langkah": LANGKAH_TRUK_RUSAK,
            "ringkasan": "Truk T-07 mogok. Agent memindahkan 2 pengiriman ke truk T-03 dan memberi tahu pelanggan.",
            "metrik": {"ditangani": 2, "notifikasi": 2, "tepat": 2, "total_rute": 2, "detik": 31, "manual_menit": 20, "hemat_menit": 19},
        },
    },
}

DATA_EN = {
    "rute": RUTE,
    "skenario": {
        "jalan_tutup": {
            "tutup": [["Jakarta", "Cirebon"]],
            "jalur": [["Jakarta", "Bogor", "Bandung", "Cirebon"]],
            "langkah": LANGKAH_JALAN_TUTUP,
            "ringkasan": "The Jakarta-Cirebon route is closed. The agent found an alternative route via Bogor and Bandung, then notified 4 customers.",
            "metrik": {"ditangani": 4, "notifikasi": 4, "tepat": 3, "total_rute": 4, "detik": 42, "manual_menit": 40, "hemat_menit": 39},
        },
        "truk_rusak": {
            "tutup": [],
            "jalur": [["Bandung", "Semarang"]],
            "langkah": LANGKAH_TRUK_RUSAK,
            "ringkasan": "Truck T-07 broke down. The agent moved 2 shipments to truck T-03 and notified the customer.",
            "metrik": {"ditangani": 2, "notifikasi": 2, "tepat": 2, "total_rute": 2, "detik": 31, "manual_menit": 20, "hemat_menit": 19},
        },
    },
}


def simpan(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Tersimpan: {path}")


def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else "both"
    lang = lang.lower()

    if lang in ("id", "both"):
        simpan(DATA_ID, SITE_DIR / "data_id.json")
    if lang in ("en", "both"):
        simpan(DATA_EN, SITE_DIR / "data_en.json")
    if lang not in ("id", "en", "both"):
        print(f"Argumen tidak dikenal: {lang}. Gunakan 'id', 'en', atau 'both'.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

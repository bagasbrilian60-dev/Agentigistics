import heapq

from ._db import query


def _graf():
    graf = {}
    for r in query("SELECT asal, tujuan, jarak_km, waktu_jam, status FROM rute"):
        if r["status"] == "tutup":
            continue
        graf.setdefault(r["asal"], []).append(
            (r["tujuan"], r["jarak_km"], r["waktu_jam"]))
        graf.setdefault(r["tujuan"], []).append(
            (r["asal"], r["jarak_km"], r["waktu_jam"]))
    return graf


def cari_rute_alternatif(asal: str, tujuan: str) -> dict:
    """Cari rute tercepat antar kota dengan menghindari jalan yang ditutup.

    Args:
        asal: Kota asal.
        tujuan: Kota tujuan.
    """
    graf = _graf()
    antrean = [(0.0, 0.0, asal, [asal])]
    dikunjungi = set()
    while antrean:
        waktu, jarak, kota, jalur = heapq.heappop(antrean)
        if kota == tujuan:
            return {"ditemukan": True, "jalur": jalur,
                    "jarak_km": jarak, "waktu_jam": round(waktu, 1)}
        if kota in dikunjungi:
            continue
        dikunjungi.add(kota)
        for tetangga, jk, wj in graf.get(kota, []):
            if tetangga not in dikunjungi:
                heapq.heappush(
                    antrean, (waktu + wj, jarak + jk, tetangga, jalur + [tetangga]))
    return {"ditemukan": False,
            "pesan": f"Tidak ada rute dari {asal} ke {tujuan}"}

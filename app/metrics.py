import json
from datetime import datetime
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "data" / "agent_log.jsonl"


def baca_log(path=LOG):
    path = Path(path)
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(b) for b in f if b.strip()]


def durasi_log(entri):
    if len(entri) < 2:
        return 0.0
    awal = datetime.fromisoformat(entri[0]["waktu"])
    akhir = datetime.fromisoformat(entri[-1]["waktu"])
    return (akhir - awal).total_seconds()


def hitung_dampak(entri, detik_agent, menit_manual=10):
    diperiksa, rute, notif = {}, {}, 0
    for e in entri:
        if e["jenis"] != "tool_call":
            continue
        h = e.get("hasil")
        if not isinstance(h, dict):
            continue
        if e["tool"] == "cek_status_pengiriman" and h.get("ditemukan"):
            diperiksa[h["id"]] = h
        elif e["tool"] == "cari_rute_alternatif" and h.get("ditemukan"):
            rute[(e["args"].get("asal"), e["args"].get("tujuan"))] = h
        elif e["tool"] == "kirim_notifikasi" and h.get("terkirim"):
            notif += 1
    tepat = total = 0
    for p in diperiksa.values():
        r = rute.get((p["asal"], p["tujuan"]))
        if r:
            total += 1
            if r["waktu_jam"] <= p["batas_waktu_jam"]:
                tepat += 1
    manual = len(diperiksa) * menit_manual
    return {
        "pengiriman_diperiksa": len(diperiksa),
        "notifikasi": notif,
        "tepat_waktu": tepat,
        "total_rute": total,
        "detik_agent": detik_agent,
        "manual_menit": manual,
        "hemat_menit": max(0.0, manual - detik_agent / 60),
    }

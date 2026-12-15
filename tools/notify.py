from datetime import datetime
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "data" / "notifikasi.log"


def kirim_notifikasi(penerima: str, pesan: str) -> dict:
    """Kirim notifikasi ke pelanggan atau tim (disimulasikan ke file log).

    Args:
        penerima: Nama penerima.
        pesan: Isi pesan.
    """
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"[{waktu}] untuk {penerima}: {pesan}\n")
    return {"terkirim": True, "penerima": penerima}

"""Pembatas mode Live untuk dashboard hosting (lapisan tampilan, bukan inti agent).

Semua state global disimpan di proses Streamlit yang sama. Hilang saat
aplikasi restart/sleep, sehingga hanya pengaman tambahan, bukan jaminan mutlak.
"""

import threading
import time
from datetime import datetime, timezone


class PembatasLive:
    def __init__(self, maks_per_sesi=1, jeda_detik=60, maks_global_per_hari=5):
        self.maks_per_sesi = max(1, int(maks_per_sesi))
        self.jeda_detik = max(0, int(jeda_detik))
        self.maks_global_per_hari = max(1, int(maks_global_per_hari))
        self._global = {}
        self._kunci = threading.Lock()

    @staticmethod
    def _hari_utc(waktu):
        return datetime.fromtimestamp(waktu, timezone.utc).strftime("%Y-%m-%d")

    def cek(self, state, sekarang=None):
        """Kembalikan (boleh, kode_alasan). state adalah st.session_state."""
        sekarang = time.time() if sekarang is None else sekarang
        if state.get("live_count", 0) >= self.maks_per_sesi:
            return False, "sesi"
        if self.jeda_detik and sekarang - state.get("live_last", 0) < self.jeda_detik:
            return False, "jeda"
        hari = self._hari_utc(sekarang)
        with self._kunci:
            if self._global.get(hari, 0) >= self.maks_global_per_hari:
                return False, "global"
        return True, ""

    def catat_berhasil(self, state, sekarang=None):
        """Hanya dipanggil setelah Live selesai berhasil; kegagalan tidak dihitung."""
        sekarang = time.time() if sekarang is None else sekarang
        state["live_count"] = state.get("live_count", 0) + 1
        state["live_last"] = sekarang
        hari = self._hari_utc(sekarang)
        with self._kunci:
            self._global[hari] = self._global.get(hari, 0) + 1
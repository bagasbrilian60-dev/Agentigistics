import json
import sys
import time
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent import llm, logger  # noqa: E402
from agent.loop import jalankan_agent  # noqa: E402
from app.metrics import baca_log, durasi_log, hitung_dampak  # noqa: E402
from data.generator import buat_data  # noqa: E402
from data.scenarios import apply_scenario  # noqa: E402
from tools._db import query  # noqa: E402

NAMA = {
    "jalan_tutup": "Jalan Bekasi-Bandung ditutup (banjir)",
    "truk_rusak": "Truk T-01 mogok di jalan",
}
NOTIF_LOG = Path(__file__).resolve().parent.parent / "data" / "notifikasi.log"

st.set_page_config(page_title="Agent Logistik", layout="wide")


def aman(sql):
    try:
        return query(sql)
    except Exception:
        return []


def gambar_jaringan(judul, abaikan_status, jalur_hijau=()):
    lokasi = aman("SELECT nama, lat, lon FROM lokasi")
    rute = aman("SELECT asal, tujuan, status FROM rute")
    pos = {l["nama"]: (l["lon"], l["lat"]) for l in lokasi}
    fig = go.Figure()
    for r in rute:
        x0, y0 = pos[r["asal"]]
        x1, y1 = pos[r["tujuan"]]
        tutup = r["status"] == "tutup" and not abaikan_status
        fig.add_trace(go.Scatter(
            x=[x0, x1], y=[y0, y1], mode="lines", showlegend=False,
            line=dict(color="#e74c3c" if tutup else "#95a5a6",
                      width=4 if tutup else 2,
                      dash="dash" if tutup else "solid"),
            hoverinfo="text",
            text=f"{r['asal']}-{r['tujuan']} ({'tutup' if tutup else 'normal'})"))
    for jalur in jalur_hijau:
        fig.add_trace(go.Scatter(
            x=[pos[k][0] for k in jalur], y=[pos[k][1] for k in jalur],
            mode="lines", showlegend=False, hoverinfo="skip",
            line=dict(color="#27ae60", width=5)))
    fig.add_trace(go.Scatter(
        x=[p[0] for p in pos.values()], y=[p[1] for p in pos.values()],
        mode="markers+text", text=list(pos), textposition="top center",
        marker=dict(size=12, color="#2980b9"), showlegend=False,
        hoverinfo="text"))
    fig.update_layout(title=judul, height=380,
                      margin=dict(l=10, r=10, t=45, b=10),
                      xaxis=dict(visible=False), yaxis=dict(visible=False))
    return fig


def tampilkan_langkah(daftar):
    n = 0
    for e in daftar:
        if e["jenis"] == "tool_call":
            n += 1
            args = json.dumps(e["args"], ensure_ascii=False)
            st.markdown(f"**{n}. `{e['tool']}`** `{args}`")
            hasil = json.dumps(e["hasil"], ensure_ascii=False, default=str)
            st.caption(hasil[:220])
        else:
            st.success(e.get("teks", ""))


def buat_hook(wadah, daftar):
    def hook(entri):
        daftar.append(entri)
        with wadah.container():
            tampilkan_langkah(daftar)
    return hook


with st.sidebar:
    st.header("Panel kontrol")
    skenario = st.selectbox("Skenario gangguan", list(NAMA),
                            format_func=NAMA.get)
    menit_manual = st.slider(
        "Asumsi waktu penanganan manual per pengiriman (menit)", 2, 30, 10)
    jalankan = st.button("Jalankan agent (live)", type="primary")
    putar = st.button("Putar ulang log terakhir")
    st.caption("Urutan model: " + " > ".join(llm.RANTAI))

st.title("Agent Logistik")
st.caption("AI agent yang mendeteksi gangguan pengiriman, menalar, "
           "lalu bertindak otomatis.")

if jalankan:
    logger.LOG.unlink(missing_ok=True)
    NOTIF_LOG.unlink(missing_ok=True)
    buat_data()
    kejadian = apply_scenario(skenario)
    info = st.empty()
    info.warning("Kejadian baru: " + kejadian["deskripsi"])
    wadah = st.empty()
    daftar = []
    logger.HOOK = buat_hook(wadah, daftar)
    mulai = time.time()
    try:
        with st.spinner("Agent bekerja, mohon tunggu..."):
            jalankan_agent(
                "PERINGATAN OTOMATIS: " + kejadian["deskripsi"] +
                ". Tangani semua pengiriman terdampak sampai tuntas.")
        st.session_state["detik"] = time.time() - mulai
    except Exception as e:
        st.error(f"Agent gagal: {e}")
    finally:
        logger.HOOK = None
    wadah.empty()
    info.empty()
    st.session_state["entri"] = baca_log()

if putar:
    entri_putar = baca_log()
    if not entri_putar:
        st.warning("Belum ada log. Jalankan agent (live) dulu.")
    else:
        wadah = st.empty()
        tampil = []
        for e in entri_putar:
            tampil.append(e)
            with wadah.container():
                tampilkan_langkah(tampil)
            time.sleep(0.8)
        wadah.empty()
        st.session_state["entri"] = entri_putar
        st.session_state["detik"] = durasi_log(entri_putar)

entri = st.session_state.get("entri")
kej = aman("SELECT deskripsi, status FROM kejadian ORDER BY id DESC LIMIT 1")
if kej:
    st.subheader("Kejadian")
    st.warning(f"{kej[0]['deskripsi']} (status: {kej[0]['status']})")

if not entri:
    st.info("Pilih skenario di panel kiri, lalu klik Jalankan agent (live) "
            "atau Putar ulang log terakhir.")
    st.stop()

d = hitung_dampak(entri, st.session_state.get("detik", 0.0), menit_manual)
st.subheader("Dampak")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Pengiriman ditangani", d["pengiriman_diperiksa"])
k2.metric("Notifikasi terkirim", d["notifikasi"])
k3.metric("Tiba sebelum batas waktu",
          f"{d['tepat_waktu']}/{d['total_rute']}" if d["total_rute"] else "n/a")
k4.metric("Waktu agent", f"{d['detik_agent']:.0f} dtk")
k5.metric("Estimasi waktu dihemat", f"{d['hemat_menit']:.0f} mnt")
st.caption("Estimasi waktu dihemat = jumlah pengiriman x asumsi waktu manual "
           "per pengiriman (slider di panel kiri) dikurangi waktu agent. "
           "Asumsi ini bisa diubah.")

st.subheader("Jaringan rute")
jalur = []
for e in entri:
    if (e["jenis"] == "tool_call" and e["tool"] == "cari_rute_alternatif"
            and isinstance(e["hasil"], dict) and e["hasil"].get("ditemukan")):
        j = tuple(e["hasil"]["jalur"])
        if j not in jalur:
            jalur.append(j)
a, b = st.columns(2)
a.plotly_chart(gambar_jaringan("Sebelum gangguan", True), key="sebelum")
b.plotly_chart(
    gambar_jaringan("Sesudah: jalan tutup (merah), rute agent (hijau)",
                    False, jalur), key="sesudah")

st.subheader("Kondisi sesudah agent bertindak")
t1, t2 = st.columns(2)
t1.markdown("**Pengiriman**")
t1.dataframe(aman(
    "SELECT id, asal, tujuan, berat_kg, pelanggan, batas_waktu_jam, status, "
    "truk_id FROM pengiriman"), hide_index=True)
t2.markdown("**Armada**")
t2.dataframe(aman(
    "SELECT id, kapasitas_kg, muatan_kg, lokasi, status FROM truk"),
    hide_index=True)

with st.expander("Jejak penalaran agent (semua langkah)", expanded=True):
    tampilkan_langkah(entri)
with st.expander("Notifikasi terkirim"):
    if NOTIF_LOG.exists():
        st.code(NOTIF_LOG.read_text(encoding="utf-8"), language=None)
    else:
        st.write("Belum ada notifikasi.")

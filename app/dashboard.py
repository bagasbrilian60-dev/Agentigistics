import html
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
from app.showcase import tampilkan_showcase  # noqa: E402
from app.style import CSS  # noqa: E402
from data.generator import buat_data  # noqa: E402
from data.scenarios import apply_scenario  # noqa: E402
from tools._db import query  # noqa: E402

NAMA = {
    "jalan_tutup": "Jalan Bekasi-Bandung ditutup (banjir)",
    "truk_rusak": "Truk T-01 mogok di jalan",
}
WARNA = {
    "daftar_kejadian_baru": "#38bdf8",
    "cek_status_pengiriman": "#38bdf8",
    "truk_tersedia": "#38bdf8",
    "cari_rute_alternatif": "#a78bfa",
    "alokasi_ulang_truk": "#a78bfa",
    "kirim_notifikasi": "#34d399",
    "selesaikan_kejadian": "#fbbf24",
}
NOTIF_LOG = Path(__file__).resolve().parent.parent / "data" / "notifikasi.log"

# --- Bahasa: baca dari query params, cadangan session_state, default id ---
VALID_LANGS = {"id", "en"}
DEFAULT_LANG = "id"
_qp = st.query_params
_lang_qp = _qp.get("lang", DEFAULT_LANG)
if _lang_qp not in VALID_LANGS:
    _lang_qp = DEFAULT_LANG
if "lang" not in st.session_state:
    st.session_state["lang"] = _lang_qp
elif _lang_qp != st.session_state["lang"]:
    st.session_state["lang"] = _lang_qp
LANG = st.session_state["lang"]

st.set_page_config(page_title="Agent Logistik", page_icon="🛰️", layout="wide")
st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)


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
            line=dict(color="#f87171" if tutup else "#475569",
                      width=4 if tutup else 2,
                      dash="dash" if tutup else "solid"),
            hoverinfo="text",
            text=f"{r['asal']}-{r['tujuan']} ({'tutup' if tutup else 'normal'})"))
    for jalur in jalur_hijau:
        xs = [pos[k][0] for k in jalur]
        ys = [pos[k][1] for k in jalur]
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines", showlegend=False, hoverinfo="skip",
            line=dict(color="rgba(52,211,153,0.22)", width=14)))
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines", showlegend=False, hoverinfo="skip",
            line=dict(color="#34d399", width=5)))
    fig.add_trace(go.Scatter(
        x=[p[0] for p in pos.values()], y=[p[1] for p in pos.values()],
        mode="markers+text", text=list(pos), textposition="top center",
        textfont=dict(color="#e2e8f0", size=13),
        marker=dict(size=15, color="#22d3ee",
                    line=dict(color="#0e7490", width=3)),
        showlegend=False, hoverinfo="text"))
    fig.update_layout(
        title=dict(text=judul, font=dict(size=15, color="#e2e8f0")),
        height=400, margin=dict(l=10, r=10, t=50, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#cbd5e1"),
        xaxis=dict(visible=False), yaxis=dict(visible=False))
    return fig


def html_langkah(daftar):
    keluar, n = [], 0
    for e in daftar:
        if e["jenis"] != "tool_call":
            continue
        n += 1
        w = WARNA.get(e["tool"], "#94a3b8")
        arg = html.escape(json.dumps(e["args"], ensure_ascii=False))
        hasil = html.escape(
            json.dumps(e["hasil"], ensure_ascii=False, default=str)[:240])
        keluar.append(
            f'<div class="langkah" style="--w:{w}"><div class="no">{n}</div>'
            f'<div><div class="nama">{e["tool"]}</div>'
            f'<div class="arg">{arg}</div>'
            f'<div class="hasil">{hasil}</div></div></div>')
    return "".join(keluar)


def tampilkan_langkah(daftar, dengan_akhir=True):
    h = html_langkah(daftar)
    if h:
        st.markdown(h, unsafe_allow_html=True)
    if dengan_akhir:
        for e in daftar:
            if e["jenis"] == "jawaban_akhir":
                st.success(e.get("teks", ""))


def buat_hook(wadah, daftar):
    def hook(entri):
        daftar.append(entri)
        with wadah.container():
            tampilkan_langkah(daftar)
    return hook


def kartu(label, nilai, ket=""):
    return (f'<div class="kartu"><div class="l">{label}</div>'
            f'<div class="v">{nilai}</div><div class="k">{ket}</div></div>')


with st.sidebar:
    st.markdown('<div class="brand">🛰️ <b>Agent Logistik</b><br>'
                '<span>Control room</span></div>', unsafe_allow_html=True)
    # --- Tombol bahasa kapsul horizontal ---
    _lang_label = "ID" if LANG == "id" else "EN"
    _new_label = st.radio(
        "Bahasa",
        options=["ID", "EN"],
        index=0 if LANG == "id" else 1,
        horizontal=True,
        label_visibility="collapsed",
        key="lang_radio_dash",
    )
    if _new_label != _lang_label:
        _new_lang = "id" if _new_label == "ID" else "en"
        st.query_params["lang"] = _new_lang
        st.session_state["lang"] = _new_lang
        st.rerun()
    skenario = st.selectbox("Skenario gangguan", list(NAMA),
                            format_func=NAMA.get)
    menit_manual = st.slider(
        "Asumsi waktu penanganan manual per pengiriman (menit)", 2, 30, 10)
    jalankan = st.button("Jalankan agent (live)", type="primary")
    putar = st.button("Putar ulang log terakhir")
    st.caption("Urutan model: " + " > ".join(llm.RANTAI))

# Bagian 1: Situs Showcase (menyatu langsung di halaman utama, tanpa iframe)
try:
    tampilkan_showcase(lang=LANG)
except (FileNotFoundError, ValueError) as exc:
    st.warning(f"Situs Showcase tidak dapat dimuat: {exc}")

# Transisi visual dari Situs Showcase menuju Control Room
st.markdown(
    '<div id="control-room" class="showcase-bridge">'
    '<span class="bridge-line"></span>'
    '<div class="bridge-text">'
    '<span class="bridge-pill">Control Room Interaktif</span>'
    '<p>Jalankan simulasi gangguan langsung, pantau penalaran AI agent, '
    'dan audit seluruh keputusan armada.</p>'
    '</div>'
    '<span class="bridge-line"></span>'
    '</div>',
    unsafe_allow_html=True)

# Bagian 2: Agent Logistik / Control Room
st.markdown(
    '<div class="hero"><h1>AGENT LOGISTIK</h1>'
    '<p>AI agent otonom yang mendeteksi gangguan pengiriman, menalar, '
    'lalu bertindak.</p>'
    '<span class="chip">Tool-using agent</span>'
    '<span class="chip">Audit log</span>'
    '<span class="chip hijau">Model fallback</span></div>',
    unsafe_allow_html=True)

if "entri" not in st.session_state:
    awal = baca_log()
    if awal:
        st.session_state["entri"] = awal
        st.session_state["detik"] = durasi_log(awal)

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
                ". Tangani semua pengiriman terdampak sampai tuntas.",
                lang=LANG,
            )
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
        log_lang = entri_putar[-1].get("_lang", "id") if entri_putar else "id"
        if log_lang != LANG:
            other = "ID" if LANG == "en" else "EN"
            st.warning(f"Log terakhir dalam bahasa {other}. Pilih bahasa {other} untuk memutar ulang, atau jalankan agent (live) dalam bahasa ini.")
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
if not entri:
    st.info("Pilih skenario di panel kiri, lalu klik Jalankan agent (live) "
            "atau Putar ulang log terakhir.")
    st.stop()

d = hitung_dampak(entri, st.session_state.get("detik", 0.0), menit_manual)
kej = aman("SELECT deskripsi, status FROM kejadian ORDER BY id DESC LIMIT 1")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Ringkasan", "Penalaran agent", "Jaringan rute", "Data"])

with tab1:
    if kej:
        selesai = kej[0]["status"] == "selesai"
        kelas = "ok" if selesai else ""
        chip = "hijau" if selesai else "merah"
        label = "DITANGANI" if selesai else "AKTIF"
        teks = html.escape(kej[0]["deskripsi"])
        st.markdown(
            f'<div class="insiden {kelas}"><span class="chip {chip}">'
            f'{label}</span> {teks}</div>', unsafe_allow_html=True)
    tepat = (f"{d['tepat_waktu']}/{d['total_rute']}"
             if d["total_rute"] else "n/a")
    isi = [
        ("Pengiriman ditangani", d["pengiriman_diperiksa"], "diperiksa agent"),
        ("Notifikasi terkirim", d["notifikasi"], "ke pelanggan"),
        ("Tiba sebelum batas", tepat, "dengan rute baru"),
        ("Waktu agent", f"{d['detik_agent']:.0f} dtk", "sampai kejadian selesai"),
        ("Estimasi waktu dihemat", f"{d['hemat_menit']:.0f} mnt",
         f"asumsi {menit_manual} mnt per pengiriman"),
    ]
    for kolom, k in zip(st.columns(5), isi):
        kolom.markdown(kartu(*k), unsafe_allow_html=True)
    st.caption("Estimasi waktu dihemat = jumlah pengiriman x asumsi waktu "
               "manual (slider di panel kiri) dikurangi waktu agent. "
               "Asumsi ini bisa diubah.")
    st.markdown("#### Ringkasan dari agent")
    for e in entri:
        if e["jenis"] == "jawaban_akhir":
            st.success(e.get("teks", ""))

with tab2:
    st.markdown("#### Jejak penalaran agent")
    tampilkan_langkah(entri, dengan_akhir=False)

with tab3:
    jalur = []
    for e in entri:
        if (e["jenis"] == "tool_call" and e["tool"] == "cari_rute_alternatif"
                and isinstance(e["hasil"], dict)
                and e["hasil"].get("ditemukan")):
            j = tuple(e["hasil"]["jalur"])
            if j not in jalur:
                jalur.append(j)
    a, b = st.columns(2)
    a.plotly_chart(gambar_jaringan("Sebelum gangguan", True),
                   theme=None, key="sebelum")
    b.plotly_chart(
        gambar_jaringan("Sesudah: jalan tutup (merah), rute agent (hijau)",
                        False, jalur), theme=None, key="sesudah")

with tab4:
    t1, t2 = st.columns(2)
    t1.markdown("**Pengiriman**")
    t1.dataframe(aman(
        "SELECT id, asal, tujuan, berat_kg, pelanggan, batas_waktu_jam, "
        "status, truk_id FROM pengiriman"), hide_index=True)
    t2.markdown("**Armada**")
    t2.dataframe(aman(
        "SELECT id, kapasitas_kg, muatan_kg, lokasi, status FROM truk"),
        hide_index=True)
    st.markdown("**Notifikasi terkirim**")
    if NOTIF_LOG.exists():
        st.code(NOTIF_LOG.read_text(encoding="utf-8"), language=None)
    else:
        st.write("Belum ada notifikasi.")

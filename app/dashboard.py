import html
import json
import os
import sys
import time
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def _secret(nama):
    try:
        nilai = st.secrets.get(nama, None)
    except Exception:
        nilai = None
    if nilai in (None, ""):
        return None
    return str(nilai)


# Salin Secrets/denv ke env SEBELUM agent.llm diimpor (agent/llm.py membaca
# os.getenv saat impor). agent/llm.py tidak diubah.
for _nama in (
    "OPENROUTER_API_KEY",
    "MODEL_CHAIN",
    "TIMEOUT_API",
    "TIMEOUT_OLLAMA",
    "LIVE_AKTIF",
    "LIVE_MAKS_PER_SESI",
    "LIVE_JEDA_DETIK",
    "LIVE_MAKS_GLOBAL_PER_HARI",
):
    if _nama not in os.environ:
        _nilai = _secret(_nama)
        if _nilai is not None:
            os.environ[_nama] = _nilai

from agent import llm, logger  # noqa: E402
from agent.loop import jalankan_agent  # noqa: E402
from app.limits import PembatasLive  # noqa: E402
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


def _bool_env(nama, default):
    nilai = os.environ.get(nama)
    if nilai is None:
        return default
    return nilai.strip().lower() in ("1", "true", "yes", "on")


def _int_env(nama, default):
    try:
        return int(os.environ.get(nama, default))
    except (TypeError, ValueError):
        return default


LIVE_AKTIF = _bool_env("LIVE_AKTIF", False)
LIVE_MAKS_PER_SESI = max(1, _int_env("LIVE_MAKS_PER_SESI", 1))
LIVE_JEDA_DETIK = max(0, _int_env("LIVE_JEDA_DETIK", 60))
LIVE_MAKS_GLOBAL_PER_HARI = max(1, _int_env("LIVE_MAKS_GLOBAL_PER_HARI", 5))
PEMBATAS = PembatasLive(LIVE_MAKS_PER_SESI, LIVE_JEDA_DETIK, LIVE_MAKS_GLOBAL_PER_HARI)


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


def _log_seed():
    for nama in ("log_jalan_tutup.jsonl", "log_truk_rusak.jsonl"):
        jalan = ROOT / "docs" / nama
        if not jalan.exists():
            continue
        hasil = []
        with jalan.open(encoding="utf-8") as f:
            for baris in f:
                if baris.strip():
                    try:
                        hasil.append(json.loads(baris))
                    except json.JSONDecodeError:
                        continue
        if hasil:
            return hasil
    return []


def baca_log_aman():
    entri = baca_log()
    return entri if entri else _log_seed()


def siapkan_data():
    if (ROOT / "data" / "logistik.db").exists():
        return
    try:
        buat_data()
    except Exception:
        pass


siapkan_data()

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
    if LIVE_AKTIF:
        jalankan = st.button("Jalankan agent (live)", type="primary")
    else:
        jalankan = st.button(
            "Jalankan agent (live)", type="primary", disabled=True)
        st.info("Live sedang nonaktif untuk pengunjung publik. "
                'Gunakan tombol "Putar ulang log terakhir" untuk membaca log.')
    putar = st.button("Putar ulang log terakhir")
    st.caption("Urutan model: " + " > ".join(llm.RANTAI))
    if LIVE_AKTIF:
        st.caption(
            f"Live: maks {LIVE_MAKS_PER_SESI}/sesi, jeda "
            f"{LIVE_JEDA_DETIK} dtk, maks "
            f"{LIVE_MAKS_GLOBAL_PER_HARI}/hari (semua pengunjung).")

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
    awal = baca_log_aman()
    if awal:
        st.session_state["entri"] = awal
        st.session_state["detik"] = durasi_log(awal)

if jalankan:
    state = st.session_state
    boleh, alasan = PEMBATAS.cek(state)
    if not boleh:
        if alasan == "sesi":
            st.warning("Kamu sudah menjalankan Live sekali di sesi ini. "
                       'Gunakan "Putar ulang log terakhir" untuk melihat hasil.')
        elif alasan == "jeda":
            sisa = max(0, LIVE_JEDA_DETIK - (time.time() - state.get("live_last", 0)))
            st.warning(f"Antara dua Live minimal {LIVE_JEDA_DETIK} detik. "
                       f"Coba lagi dalam sekitar {max(1, round(sisa / 60))} menit, "
                       "atau pakai Replay.")
        else:
            st.warning("Kuota Live harian untuk semua pengunjung sudah habis. "
                       'Gunakan "Putar ulang log terakhir" untuk melihat log.')
    else:
        entri_sebelum = state.get("entri")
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
        berhasil = False
        try:
            with st.spinner("Agent bekerja, mohon tunggu..."):
                jalankan_agent(
                    "PERINGATAN OTOMATIS: " + kejadian["deskripsi"] +
                    ". Tangani semua pengiriman terdampak sampai tuntas.",
                    lang=LANG,
                )
            st.session_state["detik"] = time.time() - mulai
            berhasil = True
        except Exception:
            st.error("Live gagal (kunci/kuota model atau layanan tidak tersedia). "
                     'Silakan coba lagi nanti atau gunakan "Putar ulang log terakhir".')
        finally:
            logger.HOOK = None
        if berhasil:
            PEMBATAS.catat_berhasil(state)
            state["entri"] = baca_log_aman()
        elif entri_sebelum:
            state["entri"] = entri_sebelum
        wadah.empty()
        info.empty()

if putar:
    entri_putar = baca_log_aman()
    if not entri_putar:
        st.warning("Belum ada log. Gunakan \"Putar ulang log terakhir\" setelah "
                   "menjalankan Live atau isi data log contoh.")
    else:
        log_lang = entri_putar[-1].get("_lang") if entri_putar else None
        if log_lang is not None and log_lang != LANG:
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

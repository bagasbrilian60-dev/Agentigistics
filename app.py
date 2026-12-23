import json
import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent.loop import jalankan_agent  # noqa: E402
from agent.logger import LOG as AGENT_LOG  # noqa: E402
from app.metrics import baca_log  # noqa: E402
from data.generator import buat_data  # noqa: E402
from data.scenarios import apply_scenario  # noqa: E402

SITE_DIR = Path(__file__).resolve().parent / "site"
REQUIRED_FILES = {
    "html": SITE_DIR / "index.html",
    "css": SITE_DIR / "style.css",
    "js": SITE_DIR / "app.js",
}

VALID_LANGS = {"id", "en"}
DEFAULT_LANG = "id"

# --- I18N Python untuk semua string antarmuka Streamlit ---
I18N_PY = {
    "id": {
        "sidebar.title": "Panel Kendali Demo",
        "sidebar.scenario": "Skenario",
        "sidebar.scenario_help": "Pilih jenis gangguan untuk simulasi demo.",
        "sidebar.mode": "Mode",
        "sidebar.mode_live": "Live",
        "sidebar.mode_replay": "Putar ulang log",
        "sidebar.replay_speed": "Kecepatan putar ulang",
        "sidebar.speed_05": "0,5x",
        "sidebar.speed_1x": "1x",
        "sidebar.speed_2x": "2x",
        "sidebar.manual_time": "Asumsi waktu penanganan manual per pengiriman (menit)",
        "sidebar.agent_lang": "Bahasa Agent Logistik",
        "sidebar.agent_lang_value": "{lang}",
        "sidebar.model_order": "Urutan model",
        "sidebar.model_order_value": "{chain}",
        "sidebar.status": "Status",
        "sidebar.status_ready": "Siap",
        "sidebar.status_running": "Sedang berjalan",
        "sidebar.status_done": "Selesai",
        "sidebar.status_failed": "Gagal",
        "sidebar.step": "Langkah {n} dari {total}",
        "sidebar.btn_reset": "Atur ulang",
        "sidebar.btn_run": "Jalankan agent (live)",
        "sidebar.btn_replay": "Putar ulang log terakhir",
        "sidebar.btn_stop": "Hentikan",
        "sidebar.btn_stop_unavailable": "Hentikan (tidak tersedia native di Streamlit)",
        "msg.no_log": "Belum ada log. Jalankan agent (live) dulu.",
        "msg.wrong_lang": "Log terakhir dalam bahasa {other}. Pilih bahasa {other} untuk memutar ulang, atau jalankan agent (live) dalam bahasa ini.",
        "msg.agent_lang": "Bahasa agent: {lang}",
        "scenario.jalan_tutup": "Jalan ditutup",
        "scenario.truk_rusak": "Truk mogok",
    },
    "en": {
        "sidebar.title": "Demo Control Panel",
        "sidebar.scenario": "Scenario",
        "sidebar.scenario_help": "Choose disruption type for demo simulation.",
        "sidebar.mode": "Mode",
        "sidebar.mode_live": "Live",
        "sidebar.mode_replay": "Replay log",
        "sidebar.replay_speed": "Replay speed",
        "sidebar.speed_05": "0.5x",
        "sidebar.speed_1x": "1x",
        "sidebar.speed_2x": "2x",
        "sidebar.manual_time": "Assumed manual handling time per shipment (minutes)",
        "sidebar.agent_lang": "Agent language",
        "sidebar.agent_lang_value": "{lang}",
        "sidebar.model_order": "Model order",
        "sidebar.model_order_value": "{chain}",
        "sidebar.status": "Status",
        "sidebar.status_ready": "Ready",
        "sidebar.status_running": "Running",
        "sidebar.status_done": "Done",
        "sidebar.status_failed": "Failed",
        "sidebar.step": "Step {n} of {total}",
        "sidebar.btn_reset": "Reset",
        "sidebar.btn_run": "Run agent (live)",
        "sidebar.btn_replay": "Replay last log",
        "sidebar.btn_stop": "Stop",
        "sidebar.btn_stop_unavailable": "Stop (not natively available in Streamlit)",
        "msg.no_log": "No log yet. Run agent (live) first.",
        "msg.wrong_lang": "Last log is in {other} language. Select {other} to replay, or run agent (live) in this language.",
        "msg.agent_lang": "Agent language: {lang}",
        "scenario.jalan_tutup": "Road closed",
        "scenario.truk_rusak": "Truck breakdown",
    },
}

def py_t(key, lang, **kwargs):
    teks = I18N_PY.get(lang, I18N_PY[DEFAULT_LANG]).get(key, key)
    if kwargs:
        teks = teks.format(**kwargs)
    return teks

# --- Baca bahasa dari query parameter, cadangan session_state, default id ---
query_params = st.query_params
lang_qp = query_params.get("lang", DEFAULT_LANG)
if lang_qp not in VALID_LANGS:
    lang_qp = DEFAULT_LANG

if "lang" not in st.session_state:
    st.session_state["lang"] = lang_qp
elif lang_qp != st.session_state["lang"]:
    st.session_state["lang"] = lang_qp

lang = st.session_state["lang"]

# Inisialisasi status agent di session_state
if "agent_status" not in st.session_state:
    st.session_state["agent_status"] = "ready"
if "agent_step" not in st.session_state:
    st.session_state["agent_step"] = "0 / 0"

st.set_page_config(
    page_title="Agent Logistik",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Sembunyikan header, footer, toolbar, dan padding bawaan Streamlit
st.markdown(
    """
    <style>
      #MainMenu, header, footer,
      [data-testid="stToolbar"],
      [data-testid="stDecoration"],
      [data-testid="stStatusWidget"] {
        display: none !important;
        visibility: hidden !important;
      }
      .block-container {
        padding: 0 !important;
        max-width: 100% !important;
      }
      [data-testid="stAppViewContainer"] {
        padding: 0 !important;
      }
      section.main > div {
        padding: 0 !important;
      }
      iframe {
        display: block;
        width: 100% !important;
        border: 0 !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# Pastikan semua file landing page tersedia
missing = [str(p.relative_to(SITE_DIR.parent)) for p in REQUIRED_FILES.values() if not p.exists()]
if missing:
    st.error(
        "File landing page berikut tidak ditemukan:\n\n- "
        + "\n- ".join(missing)
        + "\n\nPastikan seluruh file berada di folder `site/` sebelum menjalankan `streamlit run app.py`."
    )
    st.stop()

# Baca dan validasi JSON (data sesuai bahasa)
data_path = SITE_DIR / f"data_{lang}.json"
if not data_path.exists():
    data_path = SITE_DIR / "data.json"

html = REQUIRED_FILES["html"].read_text(encoding="utf-8")
css = REQUIRED_FILES["css"].read_text(encoding="utf-8")
js = REQUIRED_FILES["js"].read_text(encoding="utf-8")
try:
    data = json.loads(data_path.read_text(encoding="utf-8"))
except json.JSONDecodeError as exc:
    st.error(f"Isi `{data_path.name}` tidak valid: {exc}")
    st.stop()

# Pastikan tag link/script yang akan diganti memang ada di index.html
css_tag = '<link rel="stylesheet" href="style.css">'
js_tag = '<script src="app.js"></script>'

if css_tag not in html:
    st.error(f"Tag CSS tidak ditemukan di `site/index.html`: `{css_tag}`")
    st.stop()
if js_tag not in html:
    st.error(f"Tag JS tidak ditemukan di `site/index.html`: `{js_tag}`")
    st.stop()

# Tanam inline CSS, data JSON, dan JS
data_inline = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
js_inline = js
if "window.__DATA__" not in js_inline and "fetch('data.json')" in js_inline:
    js_inline = js_inline.replace(
        "fetch('data.json')",
        "Promise.resolve({ json: () => window.__DATA__ })",
    )
js_inline = js_inline.replace("</", "<\\/")
css_inline = css.replace("</style", "<\\/style")

html = html.replace(css_tag, f"<style>\n{css_inline}\n</style>")
html = html.replace(
    js_tag,
    f"<script>window.__LANG__ = {json.dumps(lang)};</script>\n"
    f"<script>window.__DATA__ = {data_inline};</script>\n"
    f"<script>\n{js_inline}\n</script>",
)

# --- Sidebar: panel kendali demo ---
with st.sidebar:
    st.markdown(
        f'<div style="padding: 6px 0 4px 0; font-weight: 700; font-size: .95rem;">'
        f'{py_t("sidebar.title", lang)}</div>', unsafe_allow_html=True)

    # Fallback kontrol bahasa native (jika window.parent location diblokir iframe)
    _lang_fallback = st.selectbox(
        "Bahasa / Language",
        ["id", "en"],
        index=0 if lang == "id" else 1,
        format_func=lambda x: "ID" if x == "id" else "EN",
        key="lang_fallback",
        help="Ubah bahasa jika tombol di header tidak berfungsi di dalam iframe.",
    )
    if _lang_fallback != lang:
        st.query_params["lang"] = _lang_fallback
        st.session_state["lang"] = _lang_fallback
        st.rerun()

    # Skenario
    skenario = st.selectbox(
        py_t("sidebar.scenario", lang),
        ["jalan_tutup", "truk_rusak"],
        format_func=lambda x: py_t(f"scenario.{x}", lang),
        help=py_t("sidebar.scenario_help", lang),
    )

    # Mode: Live atau Putar ulang log
    mode = st.radio(
        py_t("sidebar.mode", lang),
        [py_t("sidebar.mode_live", lang), py_t("sidebar.mode_replay", lang)],
        horizontal=True,
    )

    # Kecepatan putar ulang
    speed = st.selectbox(
        py_t("sidebar.replay_speed", lang),
        [py_t("sidebar.speed_05", lang), py_t("sidebar.speed_1x", lang), py_t("sidebar.speed_2x", lang)],
        index=1,
    )

    # Slider waktu manual
    menit_manual = st.slider(
        py_t("sidebar.manual_time", lang), 2, 30, 10)

    # Bahasa agent (info, ikut header)
    st.caption(py_t("sidebar.agent_lang", lang) + ": " + py_t("sidebar.agent_lang_value", lang, lang=lang.upper()))

    # Urutan model (buka-tutup)
    with st.expander(py_t("sidebar.model_order", lang), expanded=False):
        try:
            from agent.llm import RANTAI
            chain_text = " > ".join(RANTAI)
        except Exception:
            chain_text = "nvidia/nemotron-3.5-lightning:free > ollama:qwen3:4b"
        st.caption(py_t("sidebar.model_order_value", lang, chain=chain_text))

    st.divider()

    # Indikator status
    status_label = py_t(f"sidebar.status_{st.session_state['agent_status']}", lang)
    step_text = py_t("sidebar.step", lang, n=st.session_state["agent_step"].split(" / ")[0],
                     total=st.session_state["agent_step"].split(" / ")[1])
    st.markdown(
        f'<div style="font-size:.85rem; margin: 4px 0;">'
        f'<strong>{py_t("sidebar.status", lang)}:</strong> {status_label}<br>'
        f'<strong>{step_text}</strong>'
        f'</div>', unsafe_allow_html=True)

    st.divider()

    # Tombol aksi
    col_run, col_reset = st.columns(2)
    with col_run:
        if mode.startswith(py_t("sidebar.mode_live", lang)):
            jalankan = st.button(py_t("sidebar.btn_run", lang), type="primary", use_container_width=True)
        else:
            jalankan = st.button(py_t("sidebar.btn_replay", lang), type="primary", use_container_width=True)
    with col_reset:
        atur_ulang = st.button(py_t("sidebar.btn_reset", lang), use_container_width=True)

    # Tombol hentikan (batasan Streamlit: tidak bisa native)
    st.button(
        py_t("sidebar.btn_stop_unavailable", lang),
        disabled=True,
        help="Streamlit tidak menyediakan mekanisme native untuk membatalkan eksekusi agent yang sedang berjalan.",
        use_container_width=True,
    )

# --- Eksekusi agent dari tombol sidebar ---
if 'jalankan' in locals() and jalankan:
    st.session_state["agent_status"] = "running"
    st.session_state["agent_step"] = "0 / 0"
    try:
        buat_data()
        kejadian = apply_scenario(skenario)
        tugas = ("PERINGATAN OTOMATIS: " + kejadian["deskripsi"] +
                 ". Tangani semua pengiriman terdampak sampai tuntas.")
        if mode.startswith(py_t("sidebar.mode_live", lang)):
            with st.spinner(py_t("msg.agent_lang", lang, lang=lang.upper()) + " …"):
                hasil = jalankan_agent(tugas, lang=lang)
            st.session_state["agent_status"] = "done"
            st.session_state["agent_step"] = f"{len(baca_log())} / {len(baca_log())}"
        else:
            entri_putar = baca_log()
            if not entri_putar:
                st.warning(py_t("msg.no_log", lang))
            else:
                log_lang = entri_putar[-1].get("_lang", "id") if entri_putar else "id"
                if log_lang != lang:
                    other = "ID" if lang == "en" else "EN"
                    st.warning(py_t("msg.wrong_lang", lang, other=other))
                else:
                    st.session_state["agent_status"] = "done"
                    st.session_state["agent_step"] = f"{len(entri_putar)} / {len(entri_putar)}"
    except Exception as e:
        st.session_state["agent_status"] = "failed"
        st.error(f"Agent gagal: {e}")

if 'atur_ulang' in locals() and atur_ulang:
    st.session_state["agent_status"] = "ready"
    st.session_state["agent_step"] = "0 / 0"
    try:
        AGENT_LOG.unlink(missing_ok=True)
    except Exception:
        pass
    st.session_state.pop("entri", None)
    st.session_state.pop("detik", None)

# Suntukkan halaman situs (iframe)
components.html(html, height=950, scrolling=True)

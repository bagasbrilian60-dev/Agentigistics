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
        "rk.title": "Ruang Kendali",
        "rk.scenario": "Skenario",
        "rk.scenario_help": "Pilih jenis gangguan untuk simulasi demo.",
        "rk.mode": "Mode",
        "rk.mode_live": "Live",
        "rk.mode_replay": "Putar ulang log",
        "rk.replay_speed": "Kecepatan putar ulang",
        "rk.speed_05": "0,5x",
        "rk.speed_1x": "1x",
        "rk.speed_2x": "2x",
        "rk.manual_time": "Asumsi waktu penanganan manual per pengiriman (menit)",
        "rk.agent_lang": "Bahasa Agent Logistik",
        "rk.model_order": "Urutan model",
        "rk.status": "Status",
        "rk.status_ready": "Siap",
        "rk.status_running": "Sedang berjalan",
        "rk.status_done": "Selesai",
        "rk.status_failed": "Gagal",
        "rk.step": "Langkah {n} dari {total}",
        "rk.btn_reset": "Atur ulang",
        "rk.btn_run": "Jalankan agent (live)",
        "rk.btn_replay": "Putar ulang log terakhir",
        "rk.btn_stop": "Hentikan",
        "rk.btn_stop_unavailable": "Hentikan (tidak tersedia native di Streamlit)",
        "rk.msg.no_log": "Belum ada log. Jalankan agent (live) dulu.",
        "rk.msg.wrong_lang": "Log terakhir dalam bahasa {other}. Pilih bahasa {other} untuk memutar ulang, atau jalankan agent (live) dalam bahasa ini.",
        "rk.msg.agent_lang": "Bahasa agent: {lang}",
        "scenario.jalan_tutup": "Jalan ditutup",
        "scenario.truk_rusak": "Truk mogok",
        "auth.sign_in": "Masuk",
        "auth.sign_up": "Daftar",
        "auth.sign_out": "Keluar",
        "auth.welcome": "Halo, {name}",
        "auth.not_configured": "Autentikasi belum dikonfigurasi",
    },
    "en": {
        "rk.title": "Control Room",
        "rk.scenario": "Scenario",
        "rk.scenario_help": "Choose disruption type for demo simulation.",
        "rk.mode": "Mode",
        "rk.mode_live": "Live",
        "rk.mode_replay": "Replay log",
        "rk.replay_speed": "Replay speed",
        "rk.speed_05": "0.5x",
        "rk.speed_1x": "1x",
        "rk.speed_2x": "2x",
        "rk.manual_time": "Assumed manual handling time per shipment (minutes)",
        "rk.agent_lang": "Agent language",
        "rk.model_order": "Model order",
        "rk.status": "Status",
        "rk.status_ready": "Ready",
        "rk.status_running": "Running",
        "rk.status_done": "Done",
        "rk.status_failed": "Failed",
        "rk.step": "Step {n} of {total}",
        "rk.btn_reset": "Reset",
        "rk.btn_run": "Run agent (live)",
        "rk.btn_replay": "Replay last log",
        "rk.btn_stop": "Stop",
        "rk.btn_stop_unavailable": "Stop (not natively available in Streamlit)",
        "rk.msg.no_log": "No log yet. Run agent (live) first.",
        "rk.msg.wrong_lang": "Last log is in {other} language. Select {other} to replay, or run agent (live) in this language.",
        "rk.msg.agent_lang": "Agent language: {lang}",
        "scenario.jalan_tutup": "Road closed",
        "scenario.truk_rusak": "Truck breakdown",
        "auth.sign_in": "Sign in",
        "auth.sign_up": "Sign up",
        "auth.sign_out": "Sign out",
        "auth.welcome": "Hello, {name}",
        "auth.not_configured": "Authentication not configured",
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

# --- Konfigurasi autentikasi Clerk via st.login (OIDC) ---
def auth_tersedia():
    try:
        auth_cfg = st.secrets.get("auth", {})
        return bool(
            auth_cfg.get("client_id")
            and auth_cfg.get("client_secret")
            and auth_cfg.get("server_metadata_url")
        )
    except Exception:
        return False

AUTH_READY = auth_tersedia()

def user_login_status():
    if not AUTH_READY:
        return False
    try:
        return st.user.is_logged_in
    except Exception:
        return False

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

# --- CSS untuk header kapsul (brand + tombol bahasa) di luar iframe ---
st.markdown(
    f"""
    <style>
    :root {{
      --pink-1: #f9d9e3; --pink-2: #ef9fb7; --pink-3: #e07d9d;
      --burg-1: #8f2548; --burg-2: #5e1432; --burg-3: #2a0715;
      --ink: #4a0f26; --soft: #6b3a4c;
    }}
    .header-capsule {{
      display: flex; align-items: center; gap: 24px;
      padding: 14px 28px;
      background: linear-gradient(90deg, var(--pink-1), var(--pink-2));
      border-radius: 999px;
      border: 1px solid rgba(143, 37, 72, 0.25);
      box-shadow: 0 2px 10px rgba(0,0,0,0.1);
      z-index: 100;
      position: sticky; top: 0;
      margin-bottom: 10px;
    }}
    .header-brand {{
      font-family: 'Playfair Display', Georgia, serif;
      font-weight: 700; font-size: 1.6rem; color: var(--ink);
      line-height: 1.05; margin: 0; letter-spacing: 0.02em;
    }}
    .lang-capsule {{
      display: inline-flex; align-items: center;
      background: rgba(255,255,255,0.55);
      border: 1px solid rgba(143, 37, 72, 0.3);
      border-radius: 999px; padding: 3px;
    }}
    .lang-segment {{
      padding: 7px 18px; font-family: 'Courier New', Courier, monospace;
      font-weight: 700; font-size: 0.85rem; text-transform: uppercase;
      letter-spacing: 0.08em; border-radius: 999px;
      cursor: pointer; transition: all 300ms ease;
      color: var(--soft); opacity: 0.8;
    }}
    .lang-segment.active {{
      background: linear-gradient(135deg, var(--burg-1), var(--burg-2));
      color: #fff; opacity: 1;
      box-shadow: 0 0 14px rgba(224, 125, 157, 0.55);
    }}
    .lang-segment:focus-visible {{
      outline: 3px solid #4a0f26; outline-offset: 2px;
    }}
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

html_full = REQUIRED_FILES["html"].read_text(encoding="utf-8")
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

if css_tag not in html_full:
    st.error(f"Tag CSS tidak ditemukan di `site/index.html`: `{css_tag}`")
    st.stop()
if js_tag not in html_full:
    st.error(f"Tag JS tidak ditemukan di `site/index.html`: `{js_tag}`")
    st.stop()

# Tanam inline CSS, data JSON, dan JS ke kedua bagian HTML
data_inline = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
css_inline = css.replace("</style", "<\\/style")
js_inline = js
if "window.__DATA__" not in js_inline and "fetch('data.json')" in js_inline:
    js_inline = js_inline.replace(
        "fetch('data.json')",
        "Promise.resolve({ json: () => window.__DATA__ })",
    )
js_inline = js_inline.replace("</", "<\\/")

# Skrip bahasa dan data yang disisipkan ke setiap iframe
lang_data_script = (
    f"<script>window.__LANG__ = {json.dumps(lang)};</script>\n"
    f"<script>window.__DATA__ = {data_inline};</script>\n"
    f"<script>\n{js_inline}\n</script>"
)

# Pisahkan HTML di bagian penutup (footer) untuk menyisipkan Ruang Kendali di tengah
split_marker = "<!-- SPLIT_RUANG_KENDALI -->"
if split_marker in html_full:
    html_part1, html_part2 = html_full.split(split_marker, 1)
else:
    html_part1 = html_full
    html_part2 = ""

# Proses Part 1: CSS + bahasa + JS
html_part1 = html_part1.replace(css_tag, f"<style>{css_inline}</style>")
if js_tag in html_part1:
    html_part1 = html_part1.replace(js_tag, lang_data_script)
else:
    html_part1 = html_part1.replace("<body>", f"<body>{lang_data_script}", 1)

# Proses Part 2: CSS + bahasa + JS
if css_tag in html_part2:
    html_part2 = html_part2.replace(css_tag, f"<style>{css_inline}</style>")
else:
    html_part2 = f"<style>{css_inline}</style>\n{html_part2}"
if js_tag in html_part2:
    html_part2 = html_part2.replace(js_tag, lang_data_script)
else:
    html_part2 = html_part2.replace("</body>", lang_data_script + "</body>")

# --- Header kapsul: brand + tombol bahasa (native Streamlit, di luar iframe) ---
st.markdown('<div class="header-capsule">', unsafe_allow_html=True)
hc_brand, hc_lang, hc_akun = st.columns([3, 1, 1])
with hc_brand:
    st.markdown('<div class="header-brand">Agent<br>Logistik</div>', unsafe_allow_html=True)
with hc_lang:
    lang_label = "ID" if lang == "id" else "EN"
    new_label = st.radio(
        "Bahasa",
        options=["ID", "EN"],
        index=0 if lang == "id" else 1,
        horizontal=True,
        label_visibility="collapsed",
        key="lang_radio",
    )
    if new_label != lang_label:
        new_lang = "id" if new_label == "ID" else "en"
        st.query_params["lang"] = new_lang
        st.session_state["lang"] = new_lang
        st.rerun()
with hc_akun:
    if user_login_status():
        nama_pengguna = st.user.name or st.user.email or "Pengguna"
        st.caption(py_t("auth.welcome", lang, name=nama_pengguna))
        if st.button(py_t("auth.sign_out", lang), key="btn_logout", use_container_width=True, on_click=st.logout):
            pass
    else:
        if not AUTH_READY:
            st.caption(py_t("auth.not_configured", lang))
        col_masuk, col_daftar = st.columns(2)
        with col_masuk:
            if st.button(py_t("auth.sign_in", lang), key="btn_masuk", use_container_width=True, disabled=not AUTH_READY):
                st.login()
        with col_daftar:
            if st.button(py_t("auth.sign_up", lang), key="btn_daftar", use_container_width=True, disabled=not AUTH_READY):
                st.login()
st.markdown('</div>', unsafe_allow_html=True)

# Style tombol bahasa agar terlihat seperti kapsul toggle
st.markdown(
    """
    <style>
    div[data-testid="stHorizontalBlock"] .lang-capsule,
    .stRadio > div[role="radiogroup"] {{
      display: inline-flex; align-items: center;
      background: rgba(255,255,255,0.55);
      border: 1px solid rgba(143, 37, 72, 0.3);
      border-radius: 999px; padding: 3px;
    }}
    .stRadio > div[role="radiogroup"] label {{
      padding: 7px 18px; font-family: 'Courier New', Courier, monospace;
      font-weight: 700; font-size: 0.85rem; text-transform: uppercase;
      letter-spacing: 0.08em; border-radius: 999px;
      cursor: pointer; transition: all 300ms ease;
      color: var(--soft); opacity: 0.8; margin: 0;
    }}
    .stRadio > div[role="radiogroup"] label[data-checked="true"],
    .stRadio > div[role="radiogroup"] label[aria-checked="true"] {{
      background: linear-gradient(135deg, var(--burg-1), var(--burg-2));
      color: #fff; opacity: 1;
      box-shadow: 0 0 14px rgba(224, 125, 157, 0.55);
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Bagian 1: Situs (hero sampai Kontak) ---
components.html(html_part1, height=1350, scrolling=False)

# --- Bagian 2: Ruang Kendali (native Streamlit, antara bagian 1 dan penutup) ---
st.markdown(
    f'<div class="rk-wrapper" id="ruang-kendali"><h2 class="rk-title">{py_t("rk.title", lang)}</h2>',
    unsafe_allow_html=True,
)

rk_col1, rk_col2 = st.columns(2)
with rk_col1:
    skenario = st.selectbox(
        py_t("rk.scenario", lang),
        ["jalan_tutup", "truk_rusak"],
        format_func=lambda x: py_t(f"scenario.{x}", lang),
        help=py_t("rk.scenario_help", lang),
    )
    mode = st.radio(
        py_t("rk.mode", lang),
        [py_t("rk.mode_live", lang), py_t("rk.mode_replay", lang)],
        horizontal=True,
    )
    speed = st.selectbox(
        py_t("rk.replay_speed", lang),
        [py_t("rk.speed_05", lang), py_t("rk.speed_1x", lang), py_t("rk.speed_2x", lang)],
        index=1,
    )
    menit_manual = st.slider(
        py_t("rk.manual_time", lang), 2, 30, 10)

with rk_col2:
    st.caption(py_t("rk.agent_lang", lang) + ": " + lang.upper())
    with st.expander(py_t("rk.model_order", lang), expanded=False):
        try:
            from agent.llm import RANTAI
            chain_text = " > ".join(RANTAI)
        except Exception:
            chain_text = "nvidia/nemotron-3.5-lightning:free > ollama:qwen3:4b"
        st.caption(chain_text)

    st.divider()
    status_label = py_t(f"rk.status_{st.session_state['agent_status']}", lang)
    step_parts = st.session_state["agent_step"].split(" / ")
    step_text = py_t("rk.step", lang, n=step_parts[0], total=step_parts[1])
    st.markdown(
        f'<div style="font-size:.85rem; margin: 4px 0;">'
        f'<strong>{py_t("rk.status", lang)}:</strong> {status_label}<br>'
        f'<strong>{step_text}</strong>'
        f'</div>', unsafe_allow_html=True)

    st.divider()
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        if mode.startswith(py_t("rk.mode_live", lang)):
            jalankan = st.button(py_t("rk.btn_run", lang), type="primary", use_container_width=True)
        else:
            jalankan = st.button(py_t("rk.btn_replay", lang), type="primary", use_container_width=True)
    with btn_col2:
        atur_ulang = st.button(py_t("rk.btn_reset", lang), use_container_width=True)

    st.button(
        py_t("rk.btn_stop_unavailable", lang),
        disabled=True,
        help="Streamlit tidak menyediakan mekanisme native untuk membatalkan eksekusi agent yang sedang berjalan.",
        use_container_width=True,
    )

st.markdown('</div>', unsafe_allow_html=True)

# --- Eksekusi agent dari tombol Ruang Kendali ---
if 'jalankan' in locals() and jalankan:
    st.session_state["agent_status"] = "running"
    st.session_state["agent_step"] = "0 / 0"
    try:
        buat_data()
        kejadian = apply_scenario(skenario)
        tugas = ("PERINGATAN OTOMATIS: " + kejadian["deskripsi"] +
                 ". Tangani semua pengiriman terdampak sampai tuntas.")
        if mode.startswith(py_t("rk.mode_live", lang)):
            with st.spinner(py_t("rk.msg.agent_lang", lang, lang=lang.upper()) + " …"):
                hasil = jalankan_agent(tugas, lang=lang)
            st.session_state["agent_status"] = "done"
            st.session_state["agent_step"] = f"{len(baca_log())} / {len(baca_log())}"
        else:
            entri_putar = baca_log()
            if not entri_putar:
                st.warning(py_t("rk.msg.no_log", lang))
            else:
                log_lang = entri_putar[-1].get("_lang", "id") if entri_putar else "id"
                if log_lang != lang:
                    other = "ID" if lang == "en" else "EN"
                    st.warning(py_t("rk.msg.wrong_lang", lang, other=other))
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

# --- Bagian 3: Penutup (footer sebagai elemen paling akhir) ---
components.html(html_part2, height=300, scrolling=False)

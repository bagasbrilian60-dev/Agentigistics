CSS = """
.stApp {
  background: linear-gradient(90deg, #8f2548 0%, #5e1432 55%, #2a0715 100%);
}
section[data-testid="stSidebar"] {
  background: linear-gradient(90deg, #f9d9e3, #ef9fb7);
  border-right: 0;
}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  color: #4a0f26 !important;
}
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"],
[data-testid="stDecoration"],
[data-testid="stToolbar"] {
  display: none !important;
  height: 0 !important;
  min-height: 0 !important;
}
.block-container { padding: 0 2.2rem 2.5rem; max-width: 100%; padding-top: 0 !important; }

.brand { font-size: 1.15rem; margin-bottom: 14px; color: #4a0f26; }
.brand span { color: #6b3a4c; font-size: .8rem; letter-spacing: .08em; }

.stButton > button {
  background: #fff; color: #8f2548; border: 0; border-radius: 999px;
  padding: .55rem 1.4rem; font-weight: 600;
  transition: transform .3s, box-shadow .3s;
}
.stButton > button p { color: #8f2548; }
.stButton > button:hover {
  background: #fff; color: #8f2548; transform: translateY(-2px);
  box-shadow: 0 10px 24px rgba(0, 0, 0, .28);
}

button[data-baseweb="tab"] { color: #f6c6d4; }
button[data-baseweb="tab"][aria-selected="true"] { color: #fff; }

div[data-testid="stAlert"] {
  background: transparent !important;
  border-radius: 16px;
}
div[data-testid="stAlert"] [data-testid="stAlertContainer"] {
  border-radius: 16px;
}
div[data-testid="stAlert"] [data-testid="stAlertContainer"],
div[data-testid="stAlert"] [data-testid="stAlertContainer"] *,
div[data-testid="stAlert"] [data-testid="stAlertContentSuccess"],
div[data-testid="stAlert"] [data-testid="stAlertContentSuccess"] *,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] h1,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] h2,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] h3,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] h4,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] h5,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] h6,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] ul,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] ol,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] li,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] em,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] i,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] span,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] a,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] code,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] blockquote {
  color: #fff5f8 !important;
  -webkit-text-fill-color: #fff5f8 !important;
}
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] strong,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] b {
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
}
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] li::marker {
  color: #f9d9e3 !important;
}
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] :not(pre) > code {
  background: rgba(255, 255, 255, 0.14) !important;
  padding: 1px 6px;
  border-radius: 6px;
}
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] a {
  text-decoration: underline;
}
div[data-testid="stAlert"] [data-testid="stAlertDynamicIcon"] {
  color: #fff5f8 !important;
}

.hero {
  padding: 28px 32px; border-radius: 20px; margin-bottom: 18px;
  background: rgba(255, 255, 255, .07); border: 1px solid rgba(255, 255, 255, .25);
}
.hero h1 { margin: 0; font-size: 2.5rem; letter-spacing: .06em; color: #fff; }
.hero p { margin: 6px 0 14px; color: #f6c6d4; font-size: 1.02rem; }
.chip {
  display: inline-block; padding: 4px 12px; margin-right: 8px;
  border-radius: 999px; font-size: .76rem; background: #fff; color: #8f2548;
  font-weight: 600;
}
.chip.hijau { background: #8f2548; color: #fff; }
.chip.merah { background: #f9d9e3; color: #8f2548; }

.kartu {
  padding: 16px 18px; border-radius: 16px; background: #fff;
  box-shadow: 0 14px 30px rgba(0, 0, 0, .2);
}
.kartu .l { color: #6b3a4c; font-size: .72rem; text-transform: uppercase;
  letter-spacing: .06em; }
.kartu .v { font-size: 1.85rem; font-weight: 700; color: #8f2548; margin-top: 4px; }
.kartu .k { color: #6b3a4c; font-size: .74rem; margin-top: 2px; }

.insiden {
  padding: 16px 20px; border-radius: 16px; margin: 6px 0 16px;
  background: #fff; color: #4a0f26; font-weight: 500;
  border-left: 6px solid #8f2548;
}
.insiden.ok { border-left-color: #ef9fb7; }

.langkah {
  display: flex; gap: 14px; padding: 12px 14px; margin: 8px 0;
  border-radius: 14px; background: #fff; border-left: 4px solid var(--w);
}
.langkah .no {
  min-width: 30px; height: 30px; border-radius: 50%; background: var(--w);
  color: #fff; font-weight: 700; font-size: .85rem;
  display: flex; align-items: center; justify-content: center;
}
.langkah .nama { font-family: ui-monospace, Consolas, monospace;
  font-weight: 600; color: #4a0f26; }
.langkah .arg { color: #7a4a5c; font-family: ui-monospace, Consolas, monospace;
  font-size: .78rem; word-break: break-all; }
.langkah .hasil { color: #6b3a4c; font-size: .8rem; margin-top: 4px;
  word-break: break-all; }

/* Integrasi satu halaman: transisi halus dari Situs Showcase (CCv2) ke Control Room */
.showcase-bridge {
  display: flex;
  align-items: center;
  gap: 20px;
  margin: 28px 0 24px;
  padding: 6px 4px;
}
.bridge-line {
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(249, 217, 227, .45), transparent);
}
.bridge-text {
  text-align: center;
  max-width: 560px;
}
.bridge-pill {
  display: inline-block;
  padding: 5px 14px;
  border-radius: 999px;
  font-size: .74rem;
  font-weight: 600;
  letter-spacing: .12em;
  text-transform: uppercase;
  background: #f9d9e3;
  color: #4a0f26;
  margin-bottom: 8px;
}
.bridge-text p {
  margin: 0;
  font-size: .92rem;
  color: #f6c6d4;
}
@media (max-width: 768px) {
  .showcase-bridge { gap: 10px; margin: 20px 0 18px; }
  .bridge-line { display: none; }
  .bridge-text { max-width: 100%; }
  .block-container { padding-top: 1rem; padding-left: 1rem; padding-right: 1rem; }
}
"""

"""Komponen Streamlit CCv2 untuk merender Situs Showcase langsung di halaman utama (tanpa iframe)."""
import json
import re
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"


def _muat_body_html() -> str:
    html = (SITE_DIR / "index.html").read_text(encoding="utf-8")
    cocok = re.search(r"<body[^>]*>([\s\S]*?)</body>", html, flags=re.IGNORECASE)
    body = cocok.group(1) if cocok else html
    body = re.sub(r"<script\b[^>]*>[\s\S]*?</script>", "", body, flags=re.IGNORECASE)
    return '<div class="sc-root">\n' + body.strip() + "\n</div>"


def _muat_css() -> str:
    css = (SITE_DIR / "style.css").read_text(encoding="utf-8")
    tambahan = """
/* Integrasi langsung CCv2 (Shadow DOM): menyatu penuh dengan halaman utama Streamlit */
:host {
  display: block;
  width: 100%;
  font-family: var(--isi);
  color: #fff;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}
.sc-root {
  position: relative;
  isolation: isolate;
  width: 100%;
  --pink-1: #f9d9e3;
  --pink-2: #ef9fb7;
  --pink-3: #e07d9d;
  --burg-1: #8f2548;
  --burg-2: #5e1432;
  --burg-3: #2a0715;
  --ink: #4a0f26;
  --soft: #6b3a4c;
  --judul: 'Playfair Display', Georgia, serif;
  --isi: 'Inter', system-ui, sans-serif;
  font-family: var(--isi);
  color: #fff;
  background: transparent;
}
.rail {
  position: relative;
  top: auto;
  bottom: auto;
  left: auto;
  width: 100%;
  z-index: 5;
  padding: 18px clamp(20px, 4vw, 48px);
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  border-radius: 0 0 28px 28px;
  box-shadow: 0 12px 30px rgba(42, 7, 21, .22);
}
.brand {
  font-size: 1.3rem;
  line-height: 1.05;
  flex-shrink: 0;
}
.rail nav {
  flex-direction: row;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px 22px;
}
.rail nav a:hover {
  transform: translateY(-2px);
}
.rail-foot {
  text-align: right;
  font-size: .74rem;
  line-height: 1.35;
  flex-shrink: 0;
}
main {
  margin-left: 0;
  width: 100%;
}
.hero {
  position: relative;
  top: auto;
  min-height: min(84vh, 720px);
  padding: 76px 0 100px;
  background: linear-gradient(90deg, var(--burg-1), var(--burg-2) 55%, var(--burg-3));
}
.sec {
  position: relative;
  z-index: 2;
  padding: 104px 0;
  border-radius: 36px 36px 0 0;
  box-shadow: 0 -24px 52px rgba(0, 0, 0, .28);
  background: linear-gradient(90deg, var(--burg-1), var(--burg-2) 55%, var(--burg-3));
}
.sec:last-of-type,
.foot {
  border-radius: 36px;
  margin-bottom: 8px;
}
.wrap {
  width: min(1140px, 90%);
  margin: 0 auto;
}
.langkah-list {
  max-height: none;
  overflow: visible;
  padding-right: 0;
}
.ringkas {
  max-height: none;
  overflow: visible;
}

/* Animasi reveal berulang berbasis IntersectionObserver */
.split .w-wrap {
  display: inline-block;
  overflow: hidden;
  vertical-align: top;
  padding-bottom: .14em;
}
.split .w {
  display: inline-block;
  will-change: transform, opacity;
  transform: translateY(115%);
  opacity: 0;
  transition: none;
}
.split.in .w {
  transform: translateY(0);
  opacity: 1;
  transition:
    transform .95s cubic-bezier(.16, 1, .3, 1) calc(var(--i, 0) * 65ms),
    opacity .6s ease calc(var(--i, 0) * 65ms);
}

.fade {
  opacity: 0;
  transform: translateY(26px);
  transition: none;
}
.fade.in {
  opacity: 1;
  transform: translateY(0);
  transition:
    opacity .85s cubic-bezier(.22, 1, .36, 1),
    transform .85s cubic-bezier(.22, 1, .36, 1);
}

.grid3 > *,
.grid4 > * {
  opacity: 0;
  transform: translateY(52px);
  transition: none;
}
.grid3.in > *,
.grid4.in > * {
  opacity: 1;
  transform: translateY(0);
  transition:
    opacity .8s cubic-bezier(.22, 1, .36, 1) calc(var(--i, 0) * 110ms),
    transform .85s cubic-bezier(.22, 1, .36, 1) calc(var(--i, 0) * 110ms);
}

.card-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; margin-bottom: 14px; }
.card-top .no { margin: 0; }
.card .ic {
  flex: 0 0 auto; width: 44px; height: 44px; border-radius: 14px;
  display: grid; place-items: center; background: #fbeff3; color: var(--burg-1);
  border: 1px solid #f2d3dc;
}
.card .ic svg { width: 22px; height: 22px; }
.btn .arw { display: inline-block; transition: transform .3s cubic-bezier(.2, .8, .2, 1); }
.btn:hover .arw { transform: translateX(3px); }
.actions .btn { flex: 0 1 auto; }

.reveal > .cover {
  transform: scaleX(1);
  transform-origin: right center;
  transition: none;
}
.reveal.in > .cover {
  transform: scaleX(0);
  transition: transform 1.05s cubic-bezier(.77, 0, .175, 1);
}

#langkah .item {
  opacity: 0;
  transform: translateY(16px);
  transition: none;
}
#langkah.in .item {
  opacity: 1;
  transform: translateY(0);
  transition:
    opacity .45s ease calc(var(--i, 0) * 200ms),
    transform .45s cubic-bezier(.22, 1, .36, 1) calc(var(--i, 0) * 200ms);
}

#peta .jalur {
  transition: stroke-dashoffset 1.35s cubic-bezier(.45, 0, .25, 1) .25s;
}

@media (prefers-reduced-motion: reduce) {
  .split .w,
  .fade,
  .grid3 > *,
  .grid4 > *,
  #langkah .item {
    opacity: 1 !important;
    transform: none !important;
    transition: none !important;
  }
  .reveal > .cover {
    transform: scaleX(0) !important;
    transition: none !important;
  }
  #peta .jalur {
    stroke-dashoffset: 0 !important;
    transition: none !important;
  }
}

@media (max-width: 960px) {
  .rail {
    flex-wrap: wrap;
    padding: 16px 20px;
    gap: 12px 18px;
  }
  .rail-foot {
    display: none;
  }
  .rail nav {
    display: flex;
    justify-content: flex-start;
    gap: 8px 16px;
    font-size: .9rem;
  }
  .hero {
    min-height: auto;
    padding: 64px 0 80px;
  }
  .sec {
    padding: 72px 0;
    border-radius: 28px 28px 0 0;
  }
  .grid3, .grid4, .demo-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .wrap { width: 90%; }
  .grid3, .grid4 { grid-template-columns: 1fr; }
  .actions .btn { flex: 1 1 100%; justify-content: center; }
  .card { padding: 22px; }
  .panel { min-height: 0; }
}
"""
    return css + "\n" + tambahan


_SHOWCASE_JS = """
const stateMap = new WeakMap();

const I18N = {
  id: {
    'nav.home': 'Beranda', 'nav.problem': 'Masalah', 'nav.how': 'Cara kerja',
    'nav.demo': 'Demo', 'nav.impact': 'Dampak', 'nav.business': 'Bisnis',
    'nav.contact': 'Kontak', 'nav.ruangkendali': 'Ruang Kendali',
    'rail.foot': 'Create AI Agents Championship<br>Kategori Business',
    'hero.eyebrow': 'AI agent untuk logistik',
    'hero.title': 'Gangguan pengiriman ditangani sebelum pelanggan sempat bertanya',
    'hero.lead': 'Agent otonom yang mendeteksi gangguan, menalar, lalu bertindak: mencari rute alternatif, memindahkan muatan ke truk lain, dan memberi tahu pelanggan.',
    'hero.cta1': 'Lihat demo', 'hero.cta2': 'Cara kerja',
    'problem.eyebrow': 'Masalah',
    'problem.title': 'Satu jalan ditutup, puluhan keputusan manual',
    'slow.t': 'Lambat',
    'slow.p': 'Dispatcher memeriksa status, mencari rute, memindahkan truk, lalu menghubungi pelanggan satu per satu.',
    'error.t': 'Rawan salah',
    'error.p': 'Kapasitas truk dan batas waktu mudah terlewat saat banyak pengiriman terdampak sekaligus.',
    'audit.t': 'Sulit diaudit',
    'audit.p': 'Alasan di balik sebuah keputusan jarang tercatat, sehingga sulit ditinjau ulang.',
    'how.eyebrow': 'Cara kerja',
    'how.title': 'Empat langkah dari peringatan sampai selesai',
    'step1.t': 'Mendeteksi', 'step1.p': 'Peringatan masuk, agent membaca kejadian dan pengiriman yang terdampak.',
    'step2.t': 'Menalar', 'step2.p': 'Model bahasa memilih tool yang tepat berdasarkan data, bukan tebakan.',
    'step3.t': 'Bertindak', 'step3.p': 'Rute dialihkan, muatan dipindah, pelanggan diberi tahu.',
    'step4.t': 'Mencatat', 'step4.p': 'Setiap keputusan tersimpan sehingga bisa diaudit dan diputar ulang.',
    'why.title': 'Mengapa ini agent, bukan chatbot',
    'w1.t': 'Bertindak', 'w1.p': 'Memanggil tool untuk mengubah rute, truk, dan notifikasi.',
    'w2.t': 'Pulih sendiri', 'w2.p': 'Saat argumen salah, agent membaca pesan error lalu memperbaikinya.',
    'w3.t': 'Terukur', 'w3.p': 'Perhitungan rute dan kapasitas dikerjakan tools yang teruji.',
    'w4.t': 'Tangguh', 'w4.p': 'Berpindah model otomatis saat model utama gagal atau lambat.',
    'demo.eyebrow': 'Demo',
    'demo.title': 'Lihat agent bekerja, langkah demi langkah',
    'tab.road': 'Jalan ditutup', 'tab.truck': 'Truk mogok',
    'demo.trace': 'Jejak penalaran agent', 'demo.replay': 'Putar ulang',
    'demo.map': 'Jaringan rute',
    'cap.closed': 'Merah putus-putus: jalan tertutup. Garis tebal: rute pilihan agent.',
    'cap.truck': 'Tidak ada jalan tertutup. Agent memindahkan muatan ke truk lain.',
    'impact.eyebrow': 'Dampak',
    'impact.title': 'Angka dari kejadian yang benar-benar dijalankan',
    'm.handled': 'Pengiriman ditangani', 'm.notif': 'Notifikasi terkirim',
    'm.ontime': 'Tiba sebelum batas waktu', 'm.secs': 'Waktu agent (detik)',
    'm.manual': 'Estimasi waktu manual (menit)', 'm.saved': 'Estimasi waktu dihemat (menit)',
    'impact.note': 'Waktu manual adalah asumsi 10 menit per pengiriman, bukan hasil pengukuran. Data pengiriman adalah simulasi, sedangkan langkah agent adalah rekaman nyata.',
    'biz.eyebrow': 'Bisnis',
    'biz.title': 'Siapa yang membutuhkan, dan ke mana arahnya',
    'b1.t': 'Operator logistik', 'b1.p': 'Perusahaan pengiriman yang menangani banyak gangguan setiap hari.',
    'b2.t': 'Distributor dan manufaktur', 'b2.p': 'Pemilik armada yang janji pengirimannya bergantung pada ketepatan waktu.',
    'b3.t': 'Fulfillment e-commerce', 'b3.p': 'Gudang dengan volume pesanan tinggi dan pelanggan yang menunggu kabar.',
    'biz.note': 'Segmen di atas adalah hipotesis yang akan diuji lewat pilot.',
    'road.title': 'Peta jalan',
    'r1.tag': 'Sekarang', 'r1.t': 'Prototype', 'r1.p': 'Agent berjalan dengan data simulasi dan log yang bisa diaudit.',
    'r2.tag': 'Berikutnya', 'r2.t': 'Integrasi', 'r2.p': 'Menyambungkan tools ke TMS atau ERP perusahaan.',
    'r3.tag': 'Lalu', 'r3.t': 'Dunia nyata', 'r3.p': 'WhatsApp Business API, peta dan GPS sungguhan.',
    'r4.tag': 'Tujuan', 'r4.t': 'Pilot', 'r4.p': 'Uji dengan satu operator logistik nyata.',
    'foot.title': 'Dari simulasi ke operasi nyata',
    'foot.lead': 'Agent yang tidak hanya menjawab, tetapi menyelesaikan pekerjaan.',
    'foot.cta': 'Kembali ke atas',
    'contact.label': 'KONTAK',
    'contact.title': 'Mari kembangkan proyek berikutnya bersama',
    'contact.intro': 'Saya terbuka untuk kerja sama mengembangkan proyek logistik AI Anda. Kirim pesan atau jadwalkan obrolan.',
    'contact.email': '<span class="contact-ketik">Email</span> <span class="contact-nilai">agentigistik@gmail.com</span>',
    'contact.phone': '<span class="contact-ketik">Kontak</span> <span class="contact-nilai">+62-831-3097-9454 (Brilian)</span>',
    'contact.linkedin': '<span class="contact-ketik">LinkedIn</span> <span class="contact-nilai">Agentigistics</span>',
    'contact.cta': 'Mari bicara',
    'err.data': 'data.json tidak ditemukan. Jalankan: python docs/buat_data_situs.py'
  },
  en: {
    'nav.home': 'Home', 'nav.problem': 'Problem', 'nav.how': 'How it works',
    'nav.demo': 'Demo', 'nav.impact': 'Impact', 'nav.business': 'Business',
    'nav.contact': 'Contact', 'nav.ruangkendali': 'Control Room',
    'rail.foot': 'Create AI Agents Championship<br>Business category',
    'hero.eyebrow': 'AI agent for logistics',
    'hero.title': 'Shipment disruptions handled before customers have to ask',
    'hero.lead': 'An autonomous agent that detects disruptions, reasons about them, and acts: it finds alternative routes, moves cargo to other trucks, and notifies customers.',
    'hero.cta1': 'See the demo', 'hero.cta2': 'How it works',
    'problem.eyebrow': 'The problem',
    'problem.title': 'One road closes, dozens of manual decisions',
    'slow.t': 'Slow',
    'slow.p': 'Dispatchers check status, look for routes, reassign trucks, then contact customers one by one.',
    'error.t': 'Error-prone',
    'error.p': 'Truck capacity and deadlines are easy to miss when many shipments are affected at once.',
    'audit.t': 'Hard to audit',
    'audit.p': 'The reasoning behind a decision is rarely recorded, so it is hard to review later.',
    'how.eyebrow': 'How it works',
    'how.title': 'Four steps from alert to resolution',
    'step1.t': 'Detect', 'step1.p': 'An alert arrives and the agent reads the incident and the affected shipments.',
    'step2.t': 'Reason', 'step2.p': 'A language model picks the right tool based on data, not guesses.',
    'step3.t': 'Act', 'step3.p': 'Routes are changed, cargo is reassigned, and customers are notified.',
    'step4.t': 'Record', 'step4.p': 'Every decision is stored so it can be audited and replayed.',
    'why.title': 'Why this is an agent, not a chatbot',
    'w1.t': 'It acts', 'w1.p': 'Calls tools to change routes, trucks, and notifications.',
    'w2.t': 'Self-correcting', 'w2.p': 'When an argument is wrong, the agent reads the error message and fixes its own call.',
    'w3.t': 'Reliable', 'w3.p': 'Route and capacity calculations are done by tested tools.',
    'w4.t': 'Resilient', 'w4.p': 'Switches models automatically when the main model fails or is slow.',
    'demo.eyebrow': 'Demo',
    'demo.title': 'Watch the agent work, step by step',
    'tab.road': 'Road closed', 'tab.truck': 'Truck breakdown',
    'demo.trace': 'Agent reasoning trace', 'demo.replay': 'Replay',
    'demo.map': 'Route network',
    'cap.closed': 'Red dashed: closed road. Thick line: the route chosen by the agent.',
    'cap.truck': 'No closed roads. The agent moves the cargo to another truck.',
    'impact.eyebrow': 'Impact',
    'impact.title': 'Numbers from incidents that were actually run',
    'm.handled': 'Shipments handled', 'm.notif': 'Notifications sent',
    'm.ontime': 'Arriving before the deadline', 'm.secs': 'Agent time (seconds)',
    'm.manual': 'Estimated manual time (minutes)', 'm.saved': 'Estimated time saved (minutes)',
    'impact.note': "Manual time is an assumption of 10 minutes per shipment, not a measurement. Shipment data is simulated, while the agent's steps are a real recording.",
    'biz.eyebrow': 'Business',
    'biz.title': 'Who needs it, and where it goes next',
    'b1.t': 'Logistics operators', 'b1.p': 'Delivery companies that handle many disruptions every day.',
    'b2.t': 'Distributors and manufacturers', 'b2.p': 'Fleet owners whose delivery promises depend on punctuality.',
    'b3.t': 'E-commerce fulfillment', 'b3.p': 'Warehouses with high order volume and customers waiting for updates.',
    'biz.note': 'These segments are hypotheses to be tested through a pilot.',
    'road.title': 'Roadmap',
    'r1.tag': 'Now', 'r1.t': 'Prototype', 'r1.p': 'The agent runs on simulated data with an auditable log.',
    'r2.tag': 'Next', 'r2.t': 'Integration', 'r2.p': "Connect the tools to a company's TMS or ERP.",
    'r3.tag': 'Then', 'r3.t': 'Real world', 'r3.p': 'WhatsApp Business API, real maps and GPS.',
    'r4.tag': 'Goal', 'r4.t': 'Pilot', 'r4.p': 'Test with one real logistics operator.',
    'foot.title': 'From simulation to real operations',
    'foot.lead': "An agent that doesn't just answer, but gets the work done.",
    'foot.cta': 'Back to top',
    'contact.label': 'CONTACT',
    'contact.title': 'Let us build your next project together',
    'contact.intro': "I'm open to collaborating on your next AI logistics project. Send a message or schedule a chat.",
    'contact.email': '<span class="contact-ketik">Email</span> <span class="contact-nilai">agentigistik@gmail.com</span>',
    'contact.phone': '<span class="contact-ketik">Contact</span> <span class="contact-nilai">+62-831-3097-9454 (Brilian)</span>',
    'contact.linkedin': '<span class="contact-ketik">LinkedIn</span> <span class="contact-nilai">Agentigistics</span>',
    'contact.cta': "Let's talk",
    'err.data': 'data.json not found. Run: python docs/buat_data_situs.py'
  }
};

const NS = 'http://www.w3.org/2000/svg';
const POS = {
  Jakarta: [150, 105], Bekasi: [250, 65], Bogor: [125, 235],
  Bandung: [290, 255], Cirebon: [410, 130], Semarang: [455, 245]
};
const KAT = {
  daftar_kejadian_baru: 'baca', cek_status_pengiriman: 'baca', truk_tersedia: 'baca',
  cari_rute_alternatif: 'aksi', alokasi_ulang_truk: 'aksi',
  kirim_notifikasi: 'notif', selesaikan_kejadian: 'tutup'
};

function muatFont() {
  if (document.getElementById('ag-showcase-fonts')) return;
  const link = document.createElement('link');
  link.id = 'ag-showcase-fonts';
  link.rel = 'stylesheet';
  link.href = 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Playfair+Display:wght@500;600;700&display=swap';
  document.head.appendChild(link);
}

function cariScroller(root) {
  let cur = root instanceof ShadowRoot ? root.host : root;
  while (cur && cur !== document.body && cur !== document.documentElement) {
    const cs = window.getComputedStyle(cur);
    const ov = cs.overflowY;
    if ((ov === 'auto' || ov === 'scroll') && cur.scrollHeight > cur.clientHeight + 2) {
      return cur;
    }
    cur = cur.parentElement;
  }
  return document.querySelector('section[data-testid="stMain"]')
    || document.querySelector('[data-testid="stAppViewContainer"]')
    || document.scrollingElement
    || document.documentElement;
}

function scrollKeAtas(root) {
  const sc = cariScroller(root);
  if (sc && typeof sc.scrollTo === 'function') {
    sc.scrollTo({ top: 0, behavior: 'smooth' });
  }
  const kandidat = [
    document.querySelector('section[data-testid="stMain"]'),
    document.querySelector('[data-testid="stAppViewContainer"]'),
    document.scrollingElement,
    document.documentElement
  ];
  kandidat.forEach((el) => {
    if (el && el !== sc && typeof el.scrollTo === 'function') {
      el.scrollTo({ top: 0, behavior: 'smooth' });
    }
  });
  try {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  } catch (_) {}
}

function scrollKeTarget(target, root) {
  if (!target) return;
  const sc = cariScroller(root);
  if (sc && sc !== document.documentElement && sc !== document.body) {
    const scRect = sc.getBoundingClientRect();
    const tRect = target.getBoundingClientRect();
    const top = sc.scrollTop + (tRect.top - scRect.top) - 12;
    sc.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
  } else {
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

function pecahKata(el) {
  if (el.dataset.splitDone === '1') return;
  const kata = (el.textContent || '').trim().split(/\\s+/).filter(Boolean);
  el.textContent = '';
  kata.forEach((k, i) => {
    const bungkus = document.createElement('span');
    bungkus.className = 'w-wrap';
    const isi = document.createElement('span');
    isi.className = 'w';
    isi.style.setProperty('--i', String(i));
    isi.textContent = k;
    bungkus.appendChild(isi);
    el.appendChild(bungkus);
    if (i < kata.length - 1) el.appendChild(document.createTextNode(' '));
  });
  el.dataset.splitDone = '1';
}

function elemenSvg(nama, atribut) {
  const e = document.createElementNS(NS, nama);
  for (const k in atribut) e.setAttribute(k, atribut[k]);
  return e;
}

function ringkasArg(a) {
  return Object.keys(a || {}).map((k) => k + ': ' + a[k]).join(', ');
}

function ringkasHasil(h) {
  if (h === null || h === undefined) return '';
  const s = typeof h === 'object' ? JSON.stringify(h) : String(h);
  return s.length > 150 ? s.slice(0, 150) + '...' : s;
}

export default function (component) {
  const { data, parentElement } = component;
  if (!parentElement) return;
  muatFont();

  let bahasa = (data && data.lang) || 'id';
  if (!I18N[bahasa]) bahasa = 'id';

  function t(k) {
    return (I18N[bahasa] && I18N[bahasa][k]) || (I18N.id && I18N.id[k]) || k;
  }

  function terapkanBahasa() {
    parentElement.querySelectorAll('[data-i18n]').forEach((el) => {
      el.textContent = t(el.dataset.i18n);
    });
    parentElement.querySelectorAll('[data-i18n-html]').forEach((el) => {
      el.innerHTML = t(el.dataset.i18nHtml);
    });
  }

  // Terapkan bahasa segera
  terapkanBahasa();

  const kurangiGerak = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s) => parentElement.querySelector(s);
  const $$ = (s) => Array.from(parentElement.querySelectorAll(s));

  const scroller = cariScroller(parentElement);
  const dalamDom = !!scroller && scroller !== document.documentElement && scroller !== document.body;
  const ioRoot = dalamDom ? scroller : null;
  const scrollTarget = dalamDom ? scroller : window;

  let st = stateMap.get(parentElement);
  if (!st) {
    st = {
      data: null,
      aktif: 'jalan_tutup',
      observers: [],
      rafIds: [],
      demoTerlihat: false,
      metrikTerlihat: false
    };
    stateMap.set(parentElement, st);

    // Pecah teks judul .split sekali saja & indeks stagger untuk kartu
    $$('.split').forEach(pecahKata);
    $$('.grid3, .grid4').forEach((g) => {
      Array.from(g.children).forEach((ch, idx) => {
        ch.style.setProperty('--i', String(idx));
      });
    });

    // Navigasi anchor internal & tombol "Kembali ke atas"
    $$('a[href^="#"]').forEach((a) => {
      a.onclick = (e) => {
        const href = a.getAttribute('href');
        if (!href) return;
        e.preventDefault();
        if (href === '#hero') {
          scrollKeAtas(parentElement);
          return;
        }
        const tujuan = $(href);
        if (tujuan) scrollKeTarget(tujuan, parentElement);
      };
    });

    // Fungsi animasi angka metrik (dapat dipicu berulang kali)
    const batalRaf = () => {
      st.rafIds.forEach((id) => cancelAnimationFrame(id));
      st.rafIds = [];
    };

    const setAngka = (el, nilai, animate) => {
      if (!el) return;
      const akhir = Math.round(Number(nilai) || 0);
      if (!animate || kurangiGerak) {
        el.textContent = String(akhir);
        return;
      }
      const mulai = performance.now();
      const durasi = 1100;
      const tick = (now) => {
        const t = Math.min(1, (now - mulai) / durasi);
        const eased = 1 - Math.pow(1 - t, 3);
        el.textContent = String(Math.round(akhir * eased));
        if (t < 1) {
          const id = requestAnimationFrame(tick);
          st.rafIds.push(id);
        }
      };
      const id = requestAnimationFrame(tick);
      st.rafIds.push(id);
    };

    st.isiMetrik = (m, animate) => {
      if (!m) return;
      batalRaf();
      setAngka($('#m-ditangani'), m.ditangani, animate);
      setAngka($('#m-notif'), m.notifikasi, animate);
      const tepat = $('#m-tepat');
      if (tepat) tepat.textContent = m.total_rute ? m.tepat + '/' + m.total_rute : 'n/a';
      setAngka($('#m-detik'), m.detik, animate);
      setAngka($('#m-manual'), m.manual_menit, animate);
      setAngka($('#m-hemat'), m.hemat_menit, animate);
    };

    const resetJalur = () => {
      $$('#peta .jalur').forEach((p) => {
        if (typeof p.getTotalLength !== 'function') return;
        const len = p.getTotalLength();
        p.style.transition = 'none';
        p.style.strokeDasharray = String(len);
        p.style.strokeDashoffset = String(len);
      });
    };

    const mainkanDemo = () => {
      const daftar = $('#langkah');
      if (daftar) {
        daftar.classList.remove('in');
        void daftar.offsetWidth;
        daftar.classList.add('in');
      }
      $$('#peta .jalur').forEach((p) => {
        if (typeof p.getTotalLength !== 'function') return;
        const len = p.getTotalLength();
        p.style.transition = 'none';
        p.style.strokeDasharray = String(len);
        p.style.strokeDashoffset = String(len);
        void p.getBoundingClientRect();
        p.style.transition = '';
        p.style.strokeDashoffset = '0';
      });
    };

    st.gambarPeta = (sk) => {
      const svg = $('#peta');
      if (!svg || !st.data) return;
      svg.innerHTML = '';
      (st.data.rute || []).forEach((r) => {
        const a = POS[r.asal];
        const b = POS[r.tujuan];
        if (!a || !b) return;
        const tutup = (sk.tutup || []).some((t) =>
          (t[0] === r.asal && t[1] === r.tujuan) || (t[1] === r.asal && t[0] === r.tujuan));
        svg.appendChild(elemenSvg('line', {
          x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: tutup ? 'garis tutup' : 'garis'
        }));
      });
      (sk.jalur || []).forEach((j) => {
        const titik = j.filter((k) => POS[k]).map((k) => POS[k].join(',')).join(' ');
        svg.appendChild(elemenSvg('polyline', { points: titik, class: 'jalur' }));
      });
      Object.keys(POS).forEach((k) => {
        svg.appendChild(elemenSvg('circle', { cx: POS[k][0], cy: POS[k][1], r: 9, class: 'kota-titik' }));
        const t = elemenSvg('text', { x: POS[k][0], y: POS[k][1] - 16, class: 'kota' });
        t.textContent = k;
        svg.appendChild(t);
      });
      const cap = $('#capPeta');
      if (cap) {
        cap.textContent = (sk.tutup && sk.tutup.length)
          ? t('cap.closed')
          : t('cap.truck');
      }
      if (!kurangiGerak) resetJalur();
    };

    st.isiLangkah = (sk) => {
      const wadah = $('#langkah');
      if (!wadah) return;
      wadah.classList.remove('in');
      wadah.innerHTML = '';
      (sk.langkah || []).forEach((l, i) => {
        const item = document.createElement('div');
        item.className = 'item';
        item.dataset.kat = KAT[l.tool] || 'baca';
        item.style.setProperty('--i', String(i));
        const n = document.createElement('div');
        n.className = 'n';
        n.textContent = String(i + 1);
        const isi = document.createElement('div');
        const t = document.createElement('div');
        t.className = 't';
        t.textContent = l.tool;
        const a = document.createElement('div');
        a.className = 'a';
        a.textContent = ringkasArg(l.args);
        const h = document.createElement('div');
        h.className = 'h';
        h.textContent = ringkasHasil(l.hasil);
        isi.append(t, a, h);
        item.append(n, isi);
        wadah.appendChild(item);
      });
    };

    st.render = (nama, putar) => {
      if (!st.data || !st.data.skenario || !st.data.skenario[nama]) return;
      const sk = st.data.skenario[nama];
      st.aktif = nama;
      $$('.tab').forEach((t) => {
        t.classList.toggle('active', t.dataset.s === nama);
      });
      st.gambarPeta(sk);
      st.isiLangkah(sk);
      const ringkas = $('#ringkas');
      if (ringkas) ringkas.textContent = sk.ringkasan || '';
      st.isiMetrik(sk.metrik, putar);
      if (putar || kurangiGerak || st.demoTerlihat) {
        requestAnimationFrame(mainkanDemo);
      }
    };

    $$('.tab').forEach((t) => {
      t.onclick = () => st.render(t.dataset.s, true);
    });
    const btnPutar = $('#putar');
    if (btnPutar) {
      btnPutar.onclick = () => {
        const daftar = $('#langkah');
        if (daftar) daftar.classList.remove('in');
        resetJalur();
        requestAnimationFrame(() => requestAnimationFrame(mainkanDemo));
      };
    }

    // IntersectionObserver berulang (tidak unobserve agar animasi aktif tiap masuk viewport)
    if (!kurangiGerak && 'IntersectionObserver' in window) {
      const obsReveal = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          const el = entry.target;
          const tinggiLayar = window.innerHeight || document.documentElement.clientHeight;
          const cukupTampak = entry.isIntersecting && (
            entry.intersectionRatio >= 0.12 ||
            entry.boundingClientRect.height > tinggiLayar * 0.75
          );
          if (cukupTampak) {
            if (!el.classList.contains('in')) {
              requestAnimationFrame(() => el.classList.add('in'));
            }
          } else if (!entry.isIntersecting) {
            el.classList.remove('in');
          }
        });
      }, { root: ioRoot, threshold: [0, 0.12], rootMargin: '0px 0px -6% 0px' });

      $$('.split, .fade, .grid3, .grid4, .reveal').forEach((el) => obsReveal.observe(el));
      st.observers.push(obsReveal);

      const demoGrid = $('#demo .demo-grid');
      if (demoGrid) {
        const obsDemo = new IntersectionObserver((entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting && entry.intersectionRatio >= 0.1) {
              if (!st.demoTerlihat) {
                st.demoTerlihat = true;
                mainkanDemo();
              }
            } else if (!entry.isIntersecting) {
              st.demoTerlihat = false;
              const daftar = $('#langkah');
              if (daftar) daftar.classList.remove('in');
              resetJalur();
            }
          });
        }, { root: ioRoot, threshold: [0, 0.1] });
        obsDemo.observe(demoGrid);
        st.observers.push(obsDemo);
      }

      const metrikGrid = $('#dampak .metrics');
      if (metrikGrid) {
        const obsMetrik = new IntersectionObserver((entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting && entry.intersectionRatio >= 0.12) {
              if (!st.metrikTerlihat && st.data && st.data.skenario[st.aktif]) {
                st.metrikTerlihat = true;
                st.isiMetrik(st.data.skenario[st.aktif].metrik, true);
              }
            } else if (!entry.isIntersecting) {
              st.metrikTerlihat = false;
              batalRaf();
            }
          });
        }, { root: ioRoot, threshold: [0, 0.12] });
        obsMetrik.observe(metrikGrid);
        st.observers.push(obsMetrik);
      }
    } else {
      $$('.split, .fade, .grid3, .grid4, .reveal, #langkah').forEach((el) => el.classList.add('in'));
    }

    // Cadangan: bila observer tertunda, elemen yang sudah masuk viewport tetap tampil.
    // Observer tetap menjadi penentu replay saat melintasi masuk-keluar viewport.
    if (!kurangiGerak) {
      const periksaReveal = () => {
        const tinggi = window.innerHeight || document.documentElement.clientHeight;
        $$('.split, .fade, .grid3, .grid4, .reveal').forEach((el) => {
          if (el.classList.contains('in')) return;
          const r = el.getBoundingClientRect();
          if (r.bottom > 0 && r.top < tinggi) el.classList.add('in');
        });
      };
      let jagaT = null;
      const jagaDitunda = () => { clearTimeout(jagaT); jagaT = setTimeout(periksaReveal, 250); };
      const onScroll = () => jagaDitunda();
      scrollTarget.addEventListener('scroll', onScroll, { passive: true });
      if (scrollTarget !== window) window.addEventListener('scroll', onScroll, { passive: true });
      window.addEventListener('resize', jagaDitunda);
      setTimeout(periksaReveal, 2500);
    }
  }

  if (data && data.skenario) {
    const baru = JSON.stringify(data) !== JSON.stringify(st.data);
    st.data = data;
    if (baru) {
      const pertama = data.skenario.jalan_tutup ? 'jalan_tutup' : Object.keys(data.skenario)[0];
      st.render(pertama, false);
    }
  }

  return () => {
    st.observers.forEach((o) => o.disconnect());
    st.observers = [];
    st.rafIds.forEach((id) => cancelAnimationFrame(id));
    st.rafIds = [];
    stateMap.delete(parentElement);
  };
}
"""


_SHOWCASE_COMPONENT = st.components.v2.component(
    "agent_logistik_showcase",
    html=_muat_body_html(),
    css=_muat_css(),
    js=_SHOWCASE_JS,
    isolate_styles=True,
)


def muat_data_showcase(site_dir: Path = SITE_DIR) -> dict:
    """Baca dan validasi site/data.json."""
    path = site_dir / "data.json"
    if not path.exists():
        raise FileNotFoundError(
            f"File data tidak ditemukan: {path}. Pastikan site/data.json tersedia."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def tampilkan_showcase(lang: str = "id") -> None:
    """Render Situs Showcase langsung ke halaman utama Streamlit tanpa iframe."""
    data = muat_data_showcase()
    data["lang"] = lang
    _SHOWCASE_COMPONENT(
        key="situs_showcase_inline",
        data=data,
    )

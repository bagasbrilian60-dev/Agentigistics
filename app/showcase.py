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
          ? 'Merah putus-putus: jalan tertutup. Garis tebal: rute pilihan agent.'
          : 'Tidak ada jalan tertutup. Agent memindahkan muatan ke truk lain.';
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


def tampilkan_showcase() -> None:
    """Render Situs Showcase langsung ke halaman utama Streamlit tanpa iframe."""
    data = muat_data_showcase()
    _SHOWCASE_COMPONENT(
        key="situs_showcase_inline",
        data=data,
    )

(function () {
  const kurangiGerak = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const adaGsap = typeof gsap !== 'undefined' && typeof ScrollTrigger !== 'undefined';
  const animasi = adaGsap && !kurangiGerak;
  if (adaGsap) gsap.registerPlugin(ScrollTrigger);

  let lenis = null;
  if (typeof Lenis !== 'undefined' && !kurangiGerak) {
    lenis = new Lenis({ lerp: 0.085, wheelMultiplier: 0.9 });
    if (adaGsap) {
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add((t) => lenis.raf(t * 1000));
      gsap.ticker.lagSmoothing(0);
    } else {
      const putaran = (t) => { lenis.raf(t); requestAnimationFrame(putaran); };
      requestAnimationFrame(putaran);
    }
  }

  /* ---------- Terjemahan ---------- */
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

  const TOOL_EN = {
    daftar_kejadian_baru: 'list_new_incidents',
    cek_status_pengiriman: 'check_shipment_status',
    truk_tersedia: 'available_trucks',
    cari_rute_alternatif: 'find_alternative_route',
    alokasi_ulang_truk: 'reassign_truck',
    kirim_notifikasi: 'send_notification',
    selesaikan_kejadian: 'resolve_incident'
  };
  const KEY_EN = {
    pengiriman_id: 'shipment_id', asal: 'origin', tujuan: 'destination',
    penerima: 'recipient', pesan: 'message', kejadian_id: 'incident_id',
    catatan: 'notes', truk_id: 'truck_id', lokasi: 'location',
    min_kapasitas_kg: 'min_capacity_kg', ditemukan: 'found', jalur: 'path',
    jarak_km: 'distance_km', waktu_jam: 'time_hours', berhasil: 'success',
    alasan: 'reason', terkirim: 'sent', pelanggan: 'customer',
    berat_kg: 'weight_kg', batas_waktu_jam: 'deadline_hours',
    kapasitas_kg: 'capacity_kg', muatan_kg: 'load_kg', plat: 'plate',
    jenis: 'type', deskripsi: 'description', truk_baru: 'new_truck',
    parameter_yang_benar: 'valid_parameters'
  };
  const VAL_EN = {
    dalam_perjalanan: 'in_transit', menunggu: 'waiting', dialihkan: 'rerouted',
    tersedia: 'available', rusak: 'broken', baru: 'new', selesai: 'resolved',
    tutup: 'closed'
  };

  let bahasa = 'id';
  try { bahasa = window.__LANG__ || 'id'; } catch (e) { /* abaikan */ }
  if (!I18N[bahasa]) bahasa = 'id';

  document.addEventListener('DOMContentLoaded', () => {
    function t(k) {
      return (I18N[bahasa] && I18N[bahasa][k]) || I18N.id[k] || k;
    }

    function pecahKata(el) {
      const kata = el.textContent.trim().split(/\s+/);
      el.textContent = '';
      kata.forEach((k, i) => {
        const bungkus = document.createElement('span');
        bungkus.className = 'w-wrap';
        const isi = document.createElement('span');
        isi.className = 'w';
        isi.textContent = k;
        bungkus.appendChild(isi);
        el.appendChild(bungkus);
        if (i < kata.length - 1) el.appendChild(document.createTextNode(' '));
      });
      el.dataset.terpecah = '1';
      return el.querySelectorAll('.w');
    }

    function setTeks(el, teks) {
      el.textContent = teks;
      if (el.dataset.terpecah) pecahKata(el);
    }

    function terapkanBahasa() {
      document.documentElement.lang = bahasa;
      document.querySelectorAll('[data-i18n]').forEach((el) => setTeks(el, t(el.dataset.i18n)));
      document.querySelectorAll('[data-i18n-html]').forEach((el) => {
        el.innerHTML = t(el.dataset.i18nHtml);
      });
      document.querySelectorAll('.lang button').forEach((b) => {
        const aktifTombol = b.dataset.lang === bahasa;
        b.classList.toggle('aktif', aktifTombol);
        b.setAttribute('aria-pressed', aktifTombol ? 'true' : 'false');
      });
    }
    terapkanBahasa();

    document.querySelectorAll('a[href^="#"]').forEach((a) => {
      a.addEventListener('click', (e) => {
        const href = a.getAttribute('href');
        if (href === '#ruang-kendali') {
          try { window.parent.location.hash = 'ruang-kendali'; } catch (e) { /* abaikan */ }
          return;
        }
        const tujuan = document.querySelector(href);
        if (!tujuan) return;
        e.preventDefault();
        if (lenis) lenis.scrollTo(tujuan, { duration: 1.4 });
        else tujuan.scrollIntoView({ behavior: 'smooth' });
      });
    });

    /* ---------- Animasi ---------- */
    if (animasi) {
      document.querySelectorAll('.split').forEach((h) => {
        const kata = pecahKata(h);
        gsap.from(kata, {
          yPercent: 115, duration: 1, ease: 'power4.out', stagger: 0.07,
          scrollTrigger: { trigger: h, start: 'top 88%', once: true }
        });
      });
      gsap.utils.toArray('.fade').forEach((el) => {
        gsap.from(el, {
          y: 30, opacity: 0, duration: 0.9, ease: 'power3.out',
          scrollTrigger: { trigger: el, start: 'top 92%', once: true }
        });
      });
      gsap.utils.toArray('.grid3, .grid4').forEach((g) => {
        gsap.from(g.children, {
          y: 70, opacity: 0, duration: 0.9, stagger: 0.14, ease: 'power3.out',
          scrollTrigger: { trigger: g, start: 'top 82%', once: true }
        });
      });
      document.querySelectorAll('.reveal').forEach((r) => {
        const penutup = r.querySelector(':scope > .cover');
        const isi = r.querySelectorAll(':scope > *:not(.cover)');
        const tl = gsap.timeline({ scrollTrigger: { trigger: r, start: 'top 82%', once: true } });
        tl.fromTo(penutup, { scaleX: 1 },
          { scaleX: 0, transformOrigin: 'right center', duration: 1.1, ease: 'power4.inOut' })
          .from(isi, { opacity: 0, y: 20, duration: 0.7, stagger: 0.08, ease: 'power2.out' }, '-=0.7');
      });
      gsap.to('.hero .wrap', {
        yPercent: -6, scale: 0.94, opacity: 0.3, ease: 'none',
        scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true }
      });
      window.addEventListener('load', () => ScrollTrigger.refresh());
    }

    /* ---------- Demo ---------- */
    const adaDemo = !!document.querySelector('#demo');
    const $ = (s) => document.querySelector(s);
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
    let DATA = null;
    let aktif = 'jalan_tutup';

    function elemen(nama, atribut) {
      const e = document.createElementNS(NS, nama);
      for (const k in atribut) e.setAttribute(k, atribut[k]);
      return e;
    }

    function setCaption(sk) {
      $('#capPeta').textContent = (sk.tutup && sk.tutup.length) ? t('cap.closed') : t('cap.truck');
    }

    function gambarPeta(sk) {
      const svg = $('#peta');
      svg.innerHTML = '';
      DATA.rute.forEach((r) => {
        const a = POS[r.asal];
        const b = POS[r.tujuan];
        if (!a || !b) return;
        const tutup = (sk.tutup || []).some((x) =>
          (x[0] === r.asal && x[1] === r.tujuan) || (x[1] === r.asal && x[0] === r.tujuan));
        svg.appendChild(elemen('line', {
          x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: tutup ? 'garis tutup' : 'garis'
        }));
      });
      (sk.jalur || []).forEach((j) => {
        const titik = j.filter((k) => POS[k]).map((k) => POS[k].join(',')).join(' ');
        svg.appendChild(elemen('polyline', { points: titik, class: 'jalur' }));
      });
      Object.keys(POS).forEach((k) => {
        svg.appendChild(elemen('circle', { cx: POS[k][0], cy: POS[k][1], r: 9, class: 'kota-titik' }));
        const teks = elemen('text', { x: POS[k][0], y: POS[k][1] - 16, class: 'kota' });
        teks.textContent = k;
        svg.appendChild(teks);
      });
      setCaption(sk);
    }

    function tampilTool(nama) {
      return bahasa === 'en' ? (TOOL_EN[nama] || nama) : nama;
    }
    function ubah(v) {
      if (bahasa !== 'en') return v;
      if (Array.isArray(v)) return v.map(ubah);
      if (v && typeof v === 'object') {
        const o = {};
        Object.keys(v).forEach((k) => { o[KEY_EN[k] || k] = ubah(v[k]); });
        return o;
      }
      if (typeof v === 'string') return VAL_EN[v] || v;
      return v;
    }
    function ringkasArg(a) {
      const x = ubah(a || {});
      return Object.keys(x).map((k) => k + ': ' + x[k]).join(', ');
    }
    function ringkasHasil(h) {
      if (h === null || h === undefined) return '';
      const x = ubah(h);
      const s = typeof x === 'object' ? JSON.stringify(x) : String(x);
      return s.length > 150 ? s.slice(0, 150) + '...' : s;
    }

    function isiLangkah(sk) {
      const wadah = $('#langkah');
      wadah.innerHTML = '';
      (sk.langkah || []).forEach((l, i) => {
        const item = document.createElement('div');
        item.className = 'item';
        item.dataset.kat = KAT[l.tool] || 'baca';
        const n = document.createElement('div');
        n.className = 'n';
        n.textContent = i + 1;
        const isi = document.createElement('div');
        const nama = document.createElement('div');
        nama.className = 't';
        nama.textContent = tampilTool(l.tool);
        const a = document.createElement('div');
        a.className = 'a';
        a.textContent = ringkasArg(l.args);
        const h = document.createElement('div');
        h.className = 'h';
        h.textContent = ringkasHasil(l.hasil);
        isi.append(nama, a, h);
        item.append(n, isi);
        wadah.appendChild(item);
      });
    }

    function setAngka(el, nilai, animate) {
      const akhir = Math.round(nilai);
      if (!animate || !animasi) { el.textContent = akhir; return; }
      const o = { v: 0 };
      gsap.to(o, {
        v: akhir, duration: 1.2, ease: 'power2.out',
        onUpdate: () => { el.textContent = Math.round(o.v); }
      });
    }

    function isiMetrik(m, animate) {
      setAngka($('#m-ditangani'), m.ditangani, animate);
      setAngka($('#m-notif'), m.notifikasi, animate);
      $('#m-tepat').textContent = m.total_rute ? m.tepat + '/' + m.total_rute : 'n/a';
      setAngka($('#m-detik'), m.detik, animate);
      setAngka($('#m-manual'), m.manual_menit, animate);
      setAngka($('#m-hemat'), m.hemat_menit, animate);
    }

    function sembunyikan() {
      if (!animasi) return;
      gsap.set('#langkah .item', { opacity: 0, y: 16 });
      document.querySelectorAll('#peta .jalur').forEach((p) => {
        const panjang = p.getTotalLength();
        p.style.strokeDasharray = panjang;
        p.style.strokeDashoffset = panjang;
      });
    }

    function mainkan() {
      if (!animasi) return;
      gsap.to('#langkah .item', { opacity: 1, y: 0, duration: 0.5, stagger: 0.38, ease: 'power2.out' });
      document.querySelectorAll('#peta .jalur').forEach((p) => {
        gsap.to(p, { strokeDashoffset: 0, duration: 1.8, delay: 0.6, ease: 'power2.inOut' });
      });
    }

    function render(nama, putar) {
      const sk = DATA.skenario[nama];
      if (!sk) return;
      aktif = nama;
      document.querySelectorAll('.tab').forEach((x) =>
        x.classList.toggle('active', x.dataset.s === nama));
      gambarPeta(sk);
      isiLangkah(sk);
      $('#ringkas').textContent = sk.ringkasan || '';
      isiMetrik(sk.metrik, putar);
      sembunyikan();
      if (putar) mainkan();
    }

    function segarkanDinamis() {
      if (!DATA) return;
      const sk = DATA.skenario[aktif];
      if (!sk) return;
      isiLangkah(sk);
      setCaption(sk);
    }

    // Bahasa diatur oleh Streamlit melalui window.__LANG__ (saat muat halaman).
    // Tombol bahasa di luar iframe (native Streamlit) memicu rerun halaman.

    if (adaDemo) {
    (window.__DATA__ ? Promise.resolve(window.__DATA__) : fetch(`data_${bahasa}.json`).then((r) => r.json()))
      .then((d) => {
        DATA = d;
        const pertama = DATA.skenario.jalan_tutup ? 'jalan_tutup' : Object.keys(DATA.skenario)[0];
        render(pertama, false);
        document.querySelectorAll('.tab').forEach((x) =>
          x.addEventListener('click', () => render(x.dataset.s, true)));
        $('#putar').addEventListener('click', () => { sembunyikan(); mainkan(); });
        if (animasi) {
          ScrollTrigger.create({ trigger: '#demo .demo-grid', start: 'top 70%', once: true, onEnter: mainkan });
          ScrollTrigger.create({
            trigger: '#dampak .metrics', start: 'top 80%', once: true,
            onEnter: () => isiMetrik(DATA.skenario[aktif].metrik, true)
          });
          ScrollTrigger.refresh();
        }
      })
      .catch(() => {
        $('#ringkas').textContent = t('err.data');
      });
    }
  });
})();

/**
 * Veltor — Design Master Interactive Showcase Controller
 * Handles: accessible mobile drawer, hero 3D callout inspector, Eye/Referee layer focus,
 * 5-step flow inspector, coupled KARAR-1..6 decision matrix simulator, and role device showcase.
 */

(function () {
  'use strict';

  // Accessible mobile drawer (max-width 360px + visible 44x44 X close)
  const menuBtn = document.getElementById('veltorMenuToggle');
  const drawer = document.getElementById('veltorDrawer');
  const backdrop = document.getElementById('veltorDrawerBackdrop');
  const closeBtn = document.getElementById('veltorDrawerClose');

  function setDrawer(open) {
    if (!drawer || !backdrop) return;
    drawer.classList.toggle('is-open', open);
    backdrop.classList.toggle('is-open', open);
    drawer.setAttribute('aria-hidden', String(!open));
    if (menuBtn) menuBtn.setAttribute('aria-expanded', String(open));
    document.body.style.overflow = open ? 'hidden' : '';
    if (open && closeBtn) closeBtn.focus();
    if (!open && menuBtn) menuBtn.focus();
  }

  if (menuBtn && drawer) {
    menuBtn.addEventListener('click', () => setDrawer(true));
  }
  if (closeBtn) closeBtn.addEventListener('click', () => setDrawer(false));
  if (backdrop) backdrop.addEventListener('click', () => setDrawer(false));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && drawer && drawer.classList.contains('is-open')) {
      setDrawer(false);
    }
  });

  // Offline indicator
  const offlineBanner = document.getElementById('offlineBanner');
  function syncOnline() {
    if (!offlineBanner) return;
    offlineBanner.classList.toggle('hidden', navigator.onLine);
  }
  window.addEventListener('online', syncOnline);
  window.addEventListener('offline', syncOnline);
  syncOnline();

  // Scroll reveal (respects prefers-reduced-motion)
  const reveals = document.querySelectorAll('.v-reveal');
  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced || !('IntersectionObserver' in window)) {
    reveals.forEach((el) => el.classList.add('is-visible'));
  } else {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.1 }
    );
    reveals.forEach((el) => io.observe(el));
  }

  // Hero 3D callout inspector
  const calloutButtons = document.querySelectorAll('[data-callout]');
  const inspectorTitle = document.getElementById('stageInspectorTitle');
  const inspectorBody = document.getElementById('stageInspectorBody');
  const CALLOUT_INFO = {
    k2: {
      title: 'K2 JSON Çıkarımı',
      body: 'Görsel model yalnızca fotoğrafta net okunan ana kesici, RCD ve sigorta verilerini yapılandırır.'
    },
    unreadable: {
      title: 'unreadable Kilidi',
      body: 'Bulanık etiket, karanlık klemens veya sıva altı borular tahmin edilmez; unreadable kalır.'
    },
    sha: {
      title: 'SHA-256 Mührü',
      body: 'Yüklenen her saha görseli ve mesleki belge SHA-256 özetiyle değişmez denetim izine bağlanır.'
    }
  };
  calloutButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.callout;
      const info = CALLOUT_INFO[key];
      if (!info) return;
      calloutButtons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      if (inspectorTitle) inspectorTitle.textContent = info.title;
      if (inspectorBody) inspectorBody.textContent = info.body;
    });
  });

  // Eye & Referee Architecture switcher
  const layerButtons = document.querySelectorAll('[data-layer]');
  const domeTop = document.getElementById('domeHudTop');
  const domeBottom = document.getElementById('domeHudBottom');
  const LAYER_HUD = {
    eye: {
      top: '100m Geofence',
      topSub: 'K2 tarama öncesi konum şartı',
      bottom: 'K2 Görsel Şema',
      bottomSub: 'unreadable varsayılan kuralı'
    },
    referee: {
      top: '30:00',
      topSub: 'HMAC-SHA256 check-in bileti',
      bottom: 'KARAR-1..6',
      bottomSub: 'K1 olmadan güvenli onayı kilitli'
    }
  };
  layerButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.layer;
      const info = LAYER_HUD[key];
      if (!info) return;
      layerButtons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      if (domeTop) domeTop.innerHTML = `${info.top}<small>${info.topSub}</small>`;
      if (domeBottom) domeBottom.innerHTML = `${info.bottom}<small>${info.bottomSub}</small>`;
    });
  });

  // 5-Step Flow Inspector
  const flowButtons = document.querySelectorAll('[data-flow-step]');
  const flowText = document.getElementById('flowDetailText');
  const flowBadge = document.getElementById('flowDetailBadge');
  const FLOW_DATA = {
    '1': {
      text: 'Adres, tesis sınıfı (konut / ticari / endüstriyel) ve şebeke topolojisi (TT / TN / IT) açılışta sabitlenir.',
      badge: 'ADIM 01 · BAĞLAM'
    },
    '2': {
      text: 'Cihaz GPS konumu ile beyan adresi 100 m Haversine yarıçapında doğrulanır; 30 dakikalık HMAC check-in bileti üretilir.',
      badge: 'ADIM 02 · GEOFENCE'
    },
    '3': {
      text: 'Yalnızca fotoğrafta görülebilen pano alanları K2 JSON olarak çıkarılır; görünmeyen alanlar unreadable bırakılır.',
      badge: 'ADIM 03 · K2 TARAMA'
    },
    '4': {
      text: 'Kalibrasyonlu cihaz ölçümleri (topraklama Ohm, Zs, Meger MΩ, RCD açma, IMD) K1 kanıt sınıfıyla eklenir.',
      badge: 'ADIM 04 · K1 ÖLÇÜM'
    },
    '5': {
      text: 'Deterministik Python motoru 0-100 sabit puan ve KARAR-1..6 kodu üretir; rolüne göre L2 özet veya L3 ön rapor çıkar.',
      badge: 'ADIM 05 · NİHAİ RAPOR'
    }
  };
  flowButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const info = FLOW_DATA[btn.dataset.flowStep];
      if (!info) return;
      flowButtons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      if (flowText) flowText.textContent = info.text;
      if (flowBadge) flowBadge.textContent = info.badge;
    });
  });

  // Coupled Deterministic KARAR-1..6 Matrix Simulator (İlke 12)
  const decisionCards = document.querySelectorAll('[data-decision-card]');
  const scoreOut = document.getElementById('refereeScore');
  const codeOut = document.getElementById('refereeCode');
  const reasonOut = document.getElementById('refereeReasonText');
  const k1Input = document.getElementById('simK1');
  const rcdInput = document.getElementById('simRcd');
  const burnInput = document.getElementById('simBurn');
  const emergInput = document.getElementById('simEmergency');
  const gridButtons = document.querySelectorAll('[data-sim-grid]');
  let gridType = 'TT';

  function evaluateMatrix() {
    if (!decisionCards.length) return;
    const hasK1 = Boolean(k1Input && k1Input.checked);
    const hasRcd = Boolean(rcdInput && rcdInput.checked);
    const hasBurn = Boolean(burnInput && burnInput.checked);
    const isEmergency = Boolean(emergInput && emergInput.checked);

    let active = 'KARAR-1';
    let score = gridType === 'TT' ? 92 : gridType === 'TN' ? 90 : 88;
    let reason = `${gridType} topolojisinde K1 cihaz ölçümü ve 30 mA RCD doğrulaması mevcut; kritik görsel kusur yok.`;

    if (isEmergency) {
      active = 'KARAR-5';
      score = 0;
      reason = 'Aktif çarpılma, yanık kokusu, kıvılcım veya ıslak hacimde açık 230V tespit edildi. Analiz durdurulur; ödeme duvarından muaftır.';
    } else if (hasBurn) {
      active = 'KARAR-3';
      score = 28;
      reason = 'Pano içi termal iz veya yanık belirtisi yüksek risk oluşturur. Müdahale öncesi kullanım durdurulmalıdır.';
    } else if (!hasK1) {
      active = 'KARAR-4';
      score = 54;
      reason = `${gridType} için K1 cihaz ölçümü eksik (${gridType === 'TN' ? 'Zs' : gridType === 'IT' ? 'IMD' : 'topraklama Ohm'} / Meger / RCD). K1 olmadan asla KARAR-1 üretilmez.`;
    } else if (!hasRcd) {
      active = 'KARAR-2';
      score = 62;
      reason = 'K1 ölçümü mevcut ancak 30 mA kaçak akım koruma şalteri (RCD) doğrulanamadı. Revizyon ve yeniden test gerekir.';
    }

    decisionCards.forEach((card) => {
      card.classList.toggle('is-active', card.dataset.decisionCard === active);
    });
    if (scoreOut) scoreOut.textContent = `${score} / 100`;
    if (codeOut) codeOut.textContent = `${active} · ${gridType}`;
    if (reasonOut) reasonOut.textContent = reason;
  }

  gridButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      gridType = btn.dataset.simGrid || 'TT';
      gridButtons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      evaluateMatrix();
    });
  });

  [k1Input, rcdInput, burnInput, emergInput].forEach((input) => {
    if (input) input.addEventListener('change', evaluateMatrix);
  });
  evaluateMatrix();

  // Synchronized Desktop + Mobile Role Showcase (İlke 15)
  const roleTabs = document.querySelectorAll('[data-role-tab]');
  const ROLE_DATA = {
    eksper: {
      url: 'app.veltor / eksper-onay-kuyrugu',
      badge: 'L3 · AUDIT',
      kpi1Label: 'Rapor Seviyesi',
      kpi1Val: 'L3 Ön Rapor',
      kpi2Label: 'Denetim İzi',
      kpi2Val: 'HITL + Log',
      kpi3Label: 'Yetki Kapısı',
      kpi3Val: 'Belge Onaylı',
      panelTitle: 'Yetkili Eksper ve Mühendis Çalışma Alanı',
      bullets: [
        '7 bölümlü L3 Bilirkişi Ön Raporu şablonu ve K1 ölçüm imzası',
        'AI önerilerini Onayla / Düzelt / Reddet ile eski-yeni audit izine işleme',
        'Çevrimdışı saha kuyruğu ve SyncWorker otomatik senkronizasyon'
      ],
      phoneTag: 'ANDROID SAHA MODÜLÜ',
      phoneTitle: 'Optik Pano Tarama (K2)',
      phoneBody: '30 mA RCD etiketi ve şalter dizilimi konum kilitli olarak taranır; okunamayan alanlar otomatik unreadable kalır.'
    },
    alici: {
      url: 'app.veltor / alici-ozeti',
      badge: 'L2 · ÖZET',
      kpi1Label: 'Rapor Seviyesi',
      kpi1Val: 'L2 Özet',
      kpi2Label: 'Beta / Deneme',
      kpi2Val: '30 Gün Beta',
      kpi3Label: 'KARAR-5 Acil',
      kpi3Val: 'Ücretsiz',
      panelTitle: 'Bireysel Ev Alıcısı Karar Özeti',
      bullets: [
        'Teknik jargona boğulmadan net karar kodu ve risk açıklaması',
        'Satıcı sözlü beyanı (K4) puana dahil edilmez, şeffaf etiketlenir',
        'Aktif tehlike şüphesinde KARAR-5 acil ekranı ödeme duvarından muaftır'
      ],
      phoneTag: 'MOBİL ÖN İNCELEME',
      phoneTitle: 'Tek Bakışta Risk Durumu',
      phoneBody: 'Satın alma veya tadilat öncesi pano fotoğrafı konum kilidiyle yüklenir; eksik K1 ölçümleri açıkça bildirilir.'
    },
    emlakci: {
      url: 'app.veltor / portfoy-yonetimi',
      badge: 'L2/L3 · PORTFÖY',
      kpi1Label: 'Rapor Seviyesi',
      kpi1Val: 'L2 / L3',
      kpi2Label: 'Konum Kilidi',
      kpi2Val: '100 m Strict',
      kpi3Label: 'Yetki Kapısı',
      kpi3Val: 'Belge Onaylı',
      panelTitle: 'Emlakçı ve Portföy Ekipleri Görünümü',
      bullets: [
        'Her portföy adresi için ayrı konum ve zaman damgalı denetim oturumu',
        'Başka daireye ait pano fotoğrafı yükleme riski Haversine ile düşer',
        'Müşteriyle paylaşılabilir net yetki sınırı içeren teknik özet'
      ],
      phoneTag: 'PORTFÖY SAHA KAYDI',
      phoneTitle: 'Adres Doğrulamalı Kanıt',
      phoneBody: 'Her görsel SHA-256 özeti ve 30 dk HMAC biletiyle ilgili portföy kaydına değişmez şekilde bağlanır.'
    }
  };

  function selectRole(roleKey) {
    const info = ROLE_DATA[roleKey];
    if (!info) return;
    roleTabs.forEach((t) => t.setAttribute('aria-selected', String(t.dataset.roleTab === roleKey)));
    const setText = (id, val) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    };
    setText('mockUrl', info.url);
    setText('mockBadge', info.badge);
    setText('mockKpi1Label', info.kpi1Label);
    setText('mockKpi1Val', info.kpi1Val);
    setText('mockKpi2Label', info.kpi2Label);
    setText('mockKpi2Val', info.kpi2Val);
    setText('mockKpi3Label', info.kpi3Label);
    setText('mockKpi3Val', info.kpi3Val);
    setText('mockPanelTitle', info.panelTitle);
    setText('phoneTag', info.phoneTag);
    setText('phoneTitle', info.phoneTitle);
    setText('phoneBody', info.phoneBody);
    const list = document.getElementById('mockBullets');
    if (list) {
      list.innerHTML = info.bullets.map((b) => `<li>${b}</li>`).join('');
    }
  }

  roleTabs.forEach((tab) => {
    tab.addEventListener('click', () => selectRole(tab.dataset.roleTab));
  });
})();

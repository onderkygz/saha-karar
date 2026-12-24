/* Saha Karar · Ana Uygulama Yönlendiricisi, Projeler Görünümü, Modal ve QA Çekmecesi */
(function () {
  const VIEWS = ['projeler', 'saha', 'plan', 'karar', 'rapor'];
  let lastModalTrigger = null;

  function announce(msg) {
    const el = document.getElementById('liveRegion');
    if (!el) return;
    el.textContent = '';
    setTimeout(() => { el.textContent = msg; }, 20);
  }

  function openFindingModal(triggerEl) {
    lastModalTrigger = triggerEl || document.activeElement;
    const backdrop = document.getElementById('findingModal');
    if (!backdrop) return;
    backdrop.classList.add('open');
    backdrop.setAttribute('aria-hidden', 'false');
    const err = document.getElementById('fmError');
    if (err) err.textContent = '';
    const titleInput = document.getElementById('fmTitle');
    if (titleInput) setTimeout(() => titleInput.focus(), 20);
  }

  function closeFindingModal() {
    const backdrop = document.getElementById('findingModal');
    if (!backdrop || !backdrop.classList.contains('open')) return;
    backdrop.classList.remove('open');
    backdrop.setAttribute('aria-hidden', 'true');
    if (lastModalTrigger && typeof lastModalTrigger.focus === 'function') {
      lastModalTrigger.focus();
    }
  }

  function renderProjeler(container, state) {
    const decision = window.SahaModel.computeDecision(state);
    const k1 = window.SahaModel.getK1Summary(state);
    const openConfs = window.SahaModel.getOpenConfirmations(state);

    const k1Pct = Math.round((k1.doneCount / Math.max(1, k1.total)) * 100);
    const apiStatus = window.SahaApiAdapter ? window.SahaApiAdapter.getStatus() : { label: 'Yerel Mod' };

    container.innerHTML =
      '<div class="card project-card">' +
      '<div class="card-head">' +
      '<div>' +
      '<h1>' + state.project.name + '</h1>' +
      '<div class="muted">' + state.project.subtitle + '</div>' +
      '</div>' +
      '<div class="btn-row">' +
      '<span class="badge badge-neutral">' + apiStatus.label + '</span>' +
      '<span class="badge ' + decision.badgeClass + '">' + decision.code + '</span>' +
      '</div>' +
      '</div>' +

      '<div class="banner ' + decision.bannerClass + '">' +
      '<div><strong>' + decision.headline + '</strong><div style="font-size:13.5px;margin-top:3px;">' + decision.detail + '</div></div>' +
      '</div>' +

      '<div class="project-meta-grid">' +
      '<div class="stat-tile"><div class="stat-label">K1 Ölçüm Paketi</div><div class="stat-value mono">' + k1.doneCount + ' / ' + k1.total + '</div>' +
      '<div class="progress-track" aria-hidden="true"><div class="progress-fill' + (k1.complete ? ' complete' : '') + '" style="width:' + k1Pct + '%;"></div></div></div>' +
      '<div class="stat-tile"><div class="stat-label">Açık Saha Teyidi</div><div class="stat-value mono">' + openConfs.length + '</div></div>' +
      '<div class="stat-tile"><div class="stat-label">Kanıt Görseli</div><div class="stat-value mono">' + state.evidences.length + '</div></div>' +
      '<div class="stat-tile"><div class="stat-label">Son İşlem</div><div class="stat-value" style="font-size:15px;">' + state.project.lastActivity + '</div></div>' +
      '</div>' +

      '<div class="btn-row">' +
      '<button type="button" class="btn btn-primary" data-jump="saha">İncelemeye devam et (Saha)</button>' +
      '<button type="button" class="btn" data-jump="plan">Plan-Saha karşılaştırması</button>' +
      '<button type="button" class="btn" data-jump="karar">Karar ve K1 incelemesi</button>' +
      '<button type="button" class="btn btn-dark" data-jump="rapor">Raporu aç ve indir</button>' +
      '</div>' +
      '</div>' +

      '<div class="card" style="margin-top:16px;">' +
      '<div class="card-head"><h2>Tek Ürün, Tek Cihazda Tamamlanan Akış</h2><span class="badge badge-neutral">Örnek Veri</span></div>' +
      '<p class="muted" style="margin:0 0 12px;">Beş bölüm telefon, tablet ve masaüstünde eksiksiz açıktır. Çekim, plan işaretleme, K1 incelemesi ve rapor indirme aynı cihazda tamamlanabilir; cihaz değiştirme zorunluluğu yoktur.</p>' +
      '<div class="project-meta-grid">' +
      '<div class="stat-tile"><div class="stat-label">Telefon (390 px)</div><div style="font-size:13.5px;margin-top:4px;">Büyük çekim alanı, tek elle alt çekim çubuğu, hızlı ölçüm, ses/not ve temel rapor indirme.</div></div>' +
      '<div class="stat-tile"><div class="stat-label">Tablet (768 px)</div><div style="font-size:13.5px;margin-top:4px;">Plan-Saha kat planı, dokunmatik kalem/metin/ölçü araçları, geri al ve teyit akışı.</div></div>' +
      '<div class="stat-tile"><div class="stat-label">Masaüstü (1440 px)</div><div style="font-size:13.5px;margin-top:4px;">3 sütunlu bulgu listesi, sürüm geçmişli kanıt, K1 ölçüm paketi ve 3 dilde rapor.</div></div>' +
      '</div>' +
      '</div>';

    container.querySelectorAll('[data-jump]').forEach(btn => {
      btn.addEventListener('click', () => {
        window.SahaModel.setView(btn.dataset.jump);
        announce('Bölüm açıldı: ' + btn.dataset.jump);
      });
    });
  }

  function renderStatusStrip(state) {
    const strip = document.getElementById('statusStrip');
    if (!strip) return;
    const decision = window.SahaModel.computeDecision(state);
    let html = '';

    if (state.saveWarning) {
      html +=
        '<div class="banner banner-danger" role="alert">' +
        '<span><strong>Yerel kayıt uyarısı:</strong> ' + state.saveWarning + '</span>' +
        '<button type="button" class="btn btn-sm btn-primary" id="retrySaveBtn">Kaydı yeniden dene</button>' +
        '</div>';
    }

    html +=
      '<div class="banner ' + decision.bannerClass + '" role="status">' +
      '<span><strong>' + decision.headline + '</strong> · ' + decision.detail + '</span>' +
      '<div class="btn-row">' +
      '<button type="button" class="btn btn-sm" id="quickAddFindingBtn">+ Bulgu ekle</button>' +
      '</div>' +
      '</div>';

    strip.innerHTML = html;

    const retryBtn = document.getElementById('retrySaveBtn');
    if (retryBtn) {
      retryBtn.addEventListener('click', () => {
        if (window.SahaModel.retryPersist()) announce('Yerel kayıt yeniden denendi ve başarılı oldu.');
      });
    }
    const addBtn = document.getElementById('quickAddFindingBtn');
    if (addBtn) {
      addBtn.addEventListener('click', () => openFindingModal(addBtn));
    }
  }

  function renderTopbar(state) {
    const k1 = window.SahaModel.getK1Summary(state);
    const openConfs = window.SahaModel.getOpenConfirmations(state);

    document.querySelectorAll('.nav-tab').forEach(tab => {
      const active = tab.dataset.view === state.activeView;
      tab.setAttribute('aria-current', active ? 'page' : 'false');
    });

    const planBadge = document.getElementById('badgePlanCount');
    if (planBadge) planBadge.textContent = String(openConfs.length);
    const kararBadge = document.getElementById('badgeKararCount');
    if (kararBadge) kararBadge.textContent = String(state.findings.length);

    const k1Btn = document.getElementById('k1ScenarioToggle');
    if (k1Btn) {
      k1Btn.textContent = state.k1Scenario === 'tam' ? 'Senaryo: K1 Tam' : 'Senaryo: K1 Eksik (' + k1.doneCount + '/' + k1.total + ')';
      k1Btn.setAttribute('aria-pressed', state.k1Scenario === 'tam' ? 'true' : 'false');
    }

    const offlinePill = document.getElementById('offlinePill');
    if (offlinePill) {
      offlinePill.textContent = state.sim.offline ? 'Yerel · Çevrimdışı' : 'Yerel · Çevrimiçi';
    }
  }

  function syncQaControls(state) {
    const map = [
      ['qaOffline', state.sim.offline],
      ['qaLoading', state.sim.loading],
      ['qaStorageErr', state.sim.storageError],
      ['qaDownloadErr', state.sim.downloadError]
    ];
    map.forEach(([id, val]) => {
      const el = document.getElementById(id);
      if (el) el.checked = Boolean(val);
    });
  }

  function renderApp(state) {
    renderTopbar(state);
    renderStatusStrip(state);
    syncQaControls(state);

    VIEWS.forEach(v => {
      const sec = document.getElementById('view-' + v);
      if (!sec) return;
      sec.classList.toggle('active', state.activeView === v);
    });

    if (state.activeView === 'projeler') {
      renderProjeler(document.getElementById('view-projeler'), state);
    } else if (state.activeView === 'saha') {
      window.SahaCapture.render(document.getElementById('view-saha'), state, announce);
      document.querySelectorAll('#view-saha [data-action="open-finding-modal"]').forEach(b => {
        b.addEventListener('click', () => openFindingModal(b));
      });
    } else if (state.activeView === 'plan') {
      window.SahaPlan.render(document.getElementById('view-plan'), state, announce);
    } else if (state.activeView === 'karar') {
      window.SahaKarar.render(document.getElementById('view-karar'), state, announce, openFindingModal);
    } else if (state.activeView === 'rapor') {
      window.SahaRapor.render(document.getElementById('view-rapor'), state, announce);
    }
  }

  function init() {
    /* Nav tabs */
    document.querySelectorAll('.nav-tab').forEach(tab => {
      tab.addEventListener('click', () => {
        window.SahaModel.setView(tab.dataset.view);
        announce('Bölüm açıldı: ' + tab.textContent.trim());
      });
    });

    /* K1 Scenario toggle */
    const k1Btn = document.getElementById('k1ScenarioToggle');
    if (k1Btn) {
      k1Btn.addEventListener('click', () => {
        window.SahaModel.toggleK1Scenario();
        const s = window.SahaModel.getState();
        announce('K1 senaryosu değiştirildi: ' + (s.k1Scenario === 'tam' ? 'K1 Tam' : 'K1 Eksik'));
      });
    }

    /* Finding Modal wiring */
    const fmForm = document.getElementById('findingModalForm');
    if (fmForm) {
      fmForm.addEventListener('submit', e => {
        e.preventDefault();
        const title = document.getElementById('fmTitle').value.trim();
        const room = document.getElementById('fmRoom').value.trim();
        const diffType = document.getElementById('fmDiffType').value;
        const severity = document.getElementById('fmSeverity').value;
        const rationale = document.getElementById('fmRationale').value.trim();
        const nextStep = document.getElementById('fmNextStep').value.trim();
        const err = document.getElementById('fmError');

        if (!title || !rationale) {
          if (err) err.textContent = 'Bulgu başlığı ve gerekçe alanları boş bırakılamaz.';
          return;
        }
        const created = window.SahaModel.addFinding({ title, room, diffType, severity, rationale, nextStep });
        if (created) {
          fmForm.reset();
          closeFindingModal();
          announce('Yeni bulgu eklendi: ' + created.id + ' ' + created.title);
        }
      });
    }

    document.querySelectorAll('[data-close-modal]').forEach(btn => {
      btn.addEventListener('click', closeFindingModal);
    });

    const backdrop = document.getElementById('findingModal');
    if (backdrop) {
      backdrop.addEventListener('click', e => {
        if (e.target === backdrop) closeFindingModal();
      });
    }

    /* QA Simulation Controls */
    const bindChk = (id, key) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener('change', () => window.SahaModel.setSimFlag(key, el.checked));
    };
    bindChk('qaOffline', 'offline');
    bindChk('qaLoading', 'loading');
    bindChk('qaStorageErr', 'storageError');
    bindChk('qaDownloadErr', 'downloadError');

    const emptyBtn = document.getElementById('qaEmptyEvidence');
    if (emptyBtn) {
      emptyBtn.addEventListener('click', () => {
        window.SahaModel.clearEvidencesForEmptyTest();
        window.SahaModel.setView('saha');
        announce('Boş kanıt durumu etkinleştirildi.');
      });
    }
    const resetBtn = document.getElementById('qaResetAll');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        window.SahaModel.resetAll();
        announce('Örnek Ev verileri başlangıç durumuna sıfırlandı.');
      });
    }

    /* Keyboard shortcuts */
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') {
        closeFindingModal();
        return;
      }
      const tag = (e.target && e.target.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select' || e.metaKey || e.ctrlKey || e.altKey) return;
      const idx = Number(e.key) - 1;
      if (idx >= 0 && idx < VIEWS.length) {
        window.SahaModel.setView(VIEWS[idx]);
      }
    });

    window.SahaModel.subscribe(renderApp);
    renderApp(window.SahaModel.getState());
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();

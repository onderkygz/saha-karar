/* Saha Karar · Masaüstü Stüdyo İstemcisi (Canlı Oracle Çekirdek Bağlantısı) */
(function () {
  const DEFAULT_API = window.location.protocol.startsWith('http') && window.location.port === '8080'
    ? window.location.origin
    : 'http://92.6.72.58:8080';

  const state = {
    apiBase: DEFAULT_API,
    sessionId: null,
    userRole: 'eksper',
    selectedFile: null,
    lastReportText: '',
    lastReportMeta: null,
    lastReportSessionId: null
  };

  const $ = (id) => document.getElementById(id);

  function scrollToEl(el) {
    if (!el) return;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
  }

  function setShortcutNotice(text, type = 'neutral') {
    const el = $('locationStampBox');
    if (!el) return;
    el.className = 'notice ' + (type ? 'notice-' + type : 'notice-neutral');
    el.textContent = text;
  }

  function handleShortcut(action) {
    const fileInput = $('photoFileInput');
    const photoType = $('photoTypeSelect');
    if (action === 'new') {
      scrollToEl($('sessionForm'));
      const addr = $('addrInput');
      if (addr) addr.focus();
      return;
    }
    if (action === 'continue') {
      scrollToEl($('findingsList'));
      return;
    }
    if (action === 'teyit') {
      scrollToEl($('decisionSummaryCard'));
      return;
    }
    if (action === 'past') {
      setShortcutNotice('Geçmiş projeler: Bu prototipte geçmiş proje listesi örnek olarak gösterilmiyor. Akış ve karar mantığı bu tuşta çalışmıyor.', 'warn');
      return;
    }
    if (action === 'pano' && photoType) photoType.value = 'pano';
    if (action === 'priz' && photoType) photoType.value = 'priz';
    if (action === 'termal' && photoType) photoType.value = 'banyo_islak_hacim';
    if (action === 'plan' || action === 'verify-plan') {
      scrollToEl($('findingsList'));
      if (action === 'verify-plan') {
        setShortcutNotice('Plan teyidi: Plan–Saha farkı otomatik uygunluk üretmez. Fark teyit, eksik, fazla veya değişim olarak okunur.', 'warn');
      }
      return;
    }
    if (action === 'measure') {
      scrollToEl($('k1Form'));
      const earth = $('earthOhmInput');
      if (earth) earth.focus();
      return;
    }
    if (action === 'ai') {
      if (photoType) photoType.value = 'pano';
      if (fileInput) fileInput.click();
      return;
    }
    if (action === 'report') {
      scrollToEl($('reportOutputBox'));
      return;
    }
  }

  function setNotice(el, type, text) {
    el.className = 'notice ' + (type ? 'notice-' + type : 'notice-neutral');
    el.textContent = text;
  }

  function renderFindings(evaluation) {
    const listEl = $('findingsList');
    const countBadge = $('findingsCountBadge');
    const decBadge = $('decisionCodeBadge');
    const decCard = $('decisionSummaryCard');

    if (!evaluation) return;
    const findings = evaluation.findings || [];
    countBadge.textContent = findings.length + ' bulgu';
    decBadge.textContent = evaluation.decision_code || 'KARAR';
    decBadge.className = 'badge ' + (
      evaluation.decision_code === 'KARAR-5' || evaluation.decision_code === 'KARAR-3'
        ? 'badge-danger'
        : (evaluation.decision_code === 'KARAR-1' ? 'badge-ok' : 'badge-warn')
    );

    const missingK1 = evaluation.missing_k1_fields || evaluation.missing_k1_measurements || [];
    const k1Complete = evaluation.k1_complete === true && missingK1.length === 0;
    decCard.innerHTML =
      '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;">' +
      '<strong>' + (evaluation.status_label || evaluation.decision_code) + '</strong>' +
      '<span class="mono" style="font-weight:700;">Skor: ' + (evaluation.score != null ? evaluation.score : '-') + ' / 100</span>' +
      '</div>' +
      '<div class="muted">' +
      (k1Complete
        ? 'K1 ölçüm paketi tam.'
        : 'Eksik K1 ölçümleri: ' + (missingK1.length ? missingK1.join(', ') : 'Eksik K1 kalemleri var')) +
      '</div>';

    if (!findings.length) {
      listEl.innerHTML = '<p class="muted">Aktif kusur tespit edilmedi.</p>';
      return;
    }

    listEl.innerHTML = findings.map(f => {
      const catCls = f.category === 'A' ? 'badge-danger' : (f.category === 'B' ? 'badge-warn' : 'badge-info');
      return (
        '<div class="finding-card">' +
        '<div class="row-between">' +
        '<strong>' + f.title + '</strong>' +
        '<span class="badge ' + catCls + '">Kat ' + f.category + ' · ' + f.evidence_tier + '</span>' +
        '</div>' +
        '<div class="muted">' + (f.detail || '') + '</div>' +
        '<div class="mono muted" style="font-size:11.5px;">' + (f.standard || '') + ' · ' + (f.code || '') + '</div>' +
        '</div>'
      );
    }).join('');
  }

  async function checkHealth() {
    const badge = $('healthBadge');
    state.apiBase = ($('apiBaseInput').value || DEFAULT_API).trim().replace(/\/+$/, '');
    badge.textContent = 'Kontrol ediliyor...';
    badge.className = 'badge badge-neutral';
    try {
      const res = await fetch(state.apiBase + '/health');
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const data = await res.json();
      const activeCount = (data.vision_chain || []).filter(v => v.configured).length;
      badge.textContent = 'Canlı · ' + activeCount + ' Vision Sağlayıcı (' + data.geofence_mode + ')';
      badge.className = 'badge badge-ok';
    } catch (err) {
      badge.textContent = 'Bağlantı hatası: ' + err.message;
      badge.className = 'badge badge-danger';
    }
  }

  async function createSession(e) {
    e.preventDefault();
    state.apiBase = ($('apiBaseInput').value || DEFAULT_API).trim().replace(/\/+$/, '');
    const userRole = $('roleSelect').value;
    try {
      const res = await fetch(state.apiBase + '/api/v1/sessions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          address: $('addrInput').value.trim(),
          user_role: userRole,
          facility_class: $('facilitySelect').value,
          earthing_system: $('earthingSelect').value,
          supply_phase: $('phaseSelect').value,
          client_platform: 'web'
        })
      });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      state.sessionId = data.session_id;
      state.userRole = data.user_role;

      state.lastReportText = '';
      state.lastReportMeta = null;
      state.lastReportSessionId = null;
      $('reportOutputBox').textContent = 'Yeni oturum açıldı. Rapor üretince bu oturumun raporu burada gösterilecek.';
      $('reportMetaLine').textContent = 'Üye Rolü: - · Hedef Dil: - · Seviye: - · Model: -';
      $('downloadReportBtn').disabled = true;

      $('sessionIdBadge').textContent = data.session_id;
      $('sessionIdBadge').className = 'badge badge-ok mono';
      $('targetLangSelect').value = data.user_role;
      $('reportLevelSelect').value = data.default_report_level || 'L2';
      $('saveK1Btn').disabled = false;
      $('generateAiReportBtn').disabled = false;
      $('analyzeBtn').disabled = !state.selectedFile;

      setNotice(
        $('locationStampBox'),
        'warn',
        'Oturum açıldı (' + data.user_role + ' / ' + data.default_report_level + '). Konum damgası: ' +
        ((data.location_gate && data.location_gate.location_stamp) || 'TEST_MODE_LOCATION_UNVERIFIED')
      );
      setNotice($('visionStatusBox'), 'ok', 'Oturum hazır. Şimdi gerçek pano/priz fotoğrafı seçip canlı analiz başlatabilirsiniz.');
    } catch (err) {
      setNotice($('locationStampBox'), 'danger', 'Oturum açılamadı: ' + err.message);
    }
  }

  async function analyzePhoto() {
    if (!state.sessionId || !state.selectedFile) return;
    const btn = $('analyzeBtn');
    btn.disabled = true;
    btn.textContent = 'Analiz ediliyor...';
    setNotice($('visionStatusBox'), 'warn', 'Fotoğraf Oracle sunucuya gönderildi; NVIDIA / Gemini Vision + Kök Karakter çalışıyor...');
    try {
      const fd = new FormData();
      fd.append('file', state.selectedFile, state.selectedFile.name);
      fd.append('photo_type', $('photoTypeSelect').value);
      const res = await fetch(state.apiBase + '/api/v1/sessions/' + state.sessionId + '/vision/upload', {
        method: 'POST',
        body: fd
      });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      $('visionModelBadge').textContent = data.model || 'Vision OK';
      $('visionModelBadge').className = 'badge badge-ok mono';
      $('k2RawPre').textContent = JSON.stringify(data.vision_k2, null, 2);
      renderFindings(data.evaluation);
      setNotice(
        $('visionStatusBox'),
        'ok',
        'Analiz tamamlandı (' + data.model + '). SHA-256: ' + (data.photo_sha256 || '').slice(0, 16) + '...'
      );
    } catch (err) {
      setNotice($('visionStatusBox'), 'danger', 'Görsel analiz hatası: ' + err.message);
    } finally {
      btn.disabled = false;
      btn.textContent = 'Canlı AI ile analiz et';
    }
  }

  async function saveK1Measurements(e) {
    e.preventDefault();
    if (!state.sessionId) return;
    const meas = {};
    const earth = $('earthOhmInput').value.trim();
    const meger = $('megerInput').value.trim();
    const rcd = $('rcdTestSelect').value;
    if (earth !== '') meas.earth_resistance_ohm = Number(earth);
    if (meger !== '') meas.meger_insulation_mohm = Number(meger);
    if (rcd) meas.rcd_test_result = rcd;

    try {
      const res = await fetch(state.apiBase + '/api/v1/sessions/' + state.sessionId + '/evidence', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ measurements: meas })
      });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      renderFindings(data.evaluation);
      setNotice($('visionStatusBox'), 'ok', 'K1 ölçümleri kaydedildi ve deterministik karar güncellendi.');
    } catch (err) {
      setNotice($('visionStatusBox'), 'danger', 'K1 kayıt hatası: ' + err.message);
    }
  }

  async function generateReport() {
    const sessionId = state.sessionId;
    if (!sessionId) return;
    const btn = $('generateAiReportBtn');
    const lang = $('targetLangSelect').value;
    const level = $('reportLevelSelect').value;
    btn.disabled = true;
    btn.textContent = 'Rapor üretiliyor...';
    $('downloadReportBtn').disabled = true;
    $('reportOutputBox').textContent = 'Kök Karakter (Mod B) seçilen hedef dilde raporu hazırlıyor...';
    try {
      const url = state.apiBase + '/api/v1/sessions/' + sessionId + '/report?level=' + level + '&lang=' + lang + '&narrate=true';
      const res = await fetch(url);
      if (!res.ok) throw new Error(await res.text());
      if (sessionId !== state.sessionId) return;
      const data = await res.json();
      state.lastReportText = data.narrated_markdown || data.report_markdown || '';
      state.lastReportMeta = { lang: data.target_lang, level: data.level, model: data.narration_model };
      state.lastReportSessionId = sessionId;
      $('reportMetaLine').textContent =
        'Üye Rolü: ' + data.session_user_role + ' · Hedef Dil: ' + data.target_lang +
        ' · Seviye: ' + data.level + ' · Model: ' + (data.narration_model || 'deterministik');
      $('reportOutputBox').textContent = state.lastReportText;
      $('downloadReportBtn').disabled = false;
    } catch (err) {
      $('reportOutputBox').textContent = 'Rapor üretilemedi: ' + err.message;
    } finally {
      btn.disabled = false;
      btn.textContent = 'Kök Karakter (Mod B) Rapor Üret';
    }
  }

  function downloadReportHtml() {
    if (!state.lastReportText || state.lastReportSessionId !== state.sessionId) return;
    const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    const html =
      '<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Saha Karar Raporu</title>' +
      '<style>body{font-family:-apple-system,Segoe UI,Arial,sans-serif;max-width:860px;margin:28px auto;padding:0 18px;color:#161D21;line-height:1.6;}pre{white-space:pre-wrap;font-family:inherit;}</style>' +
      '</head><body><h1>Saha Karar Teknik Karar Destek Raporu</h1><pre>' + esc(state.lastReportText) + '</pre></body></html>';
    const blob = new Blob([html], { type: 'text/html;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'saha-karar-' + (state.sessionId || 'rapor') + '-' + (state.lastReportMeta ? state.lastReportMeta.lang : 'tr') + '.html';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1500);
  }

  function init() {
    $('apiBaseInput').value = DEFAULT_API;
    $('checkHealthBtn').addEventListener('click', checkHealth);
    $('shortcutGrid').addEventListener('click', (event) => {
      const button = event.target.closest('[data-shortcut]');
      if (button) handleShortcut(button.dataset.shortcut);
    });
    $('sessionForm').addEventListener('submit', createSession);
    $('k1Form').addEventListener('submit', saveK1Measurements);
    $('analyzeBtn').addEventListener('click', analyzePhoto);
    $('generateAiReportBtn').addEventListener('click', generateReport);
    $('downloadReportBtn').addEventListener('click', downloadReportHtml);

    $('photoFileInput').addEventListener('change', () => {
      const f = $('photoFileInput').files && $('photoFileInput').files[0];
      if (!f) return;
      state.selectedFile = f;
      $('photoFileName').textContent = f.name + ' (' + Math.round(f.size / 1024) + ' KB)';
      $('photoPreviewImg').src = URL.createObjectURL(f);
      $('photoPreviewWrap').classList.remove('hidden');
      $('analyzeBtn').disabled = !state.sessionId;
    });

    checkHealth();
  }

  document.addEventListener('DOMContentLoaded', init);
})();

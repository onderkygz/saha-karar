/* Saha Karar · Saha Kapture Modülü (390px Telefon Öncelikli) */
window.SahaCapture = (function () {
  function renderEvidenceSvg(scene, layer) {
    const marked = layer === 'marked';
    if (scene === 'panel_rcd') {
      return (
        '<svg viewBox="0 0 640 400" role="img" aria-label="Daire sigorta panosu 30 mA AC tipi RCD kanıt görseli">' +
        '<rect width="640" height="400" fill="#1B2429"/>' +
        '<rect x="70" y="34" width="500" height="332" rx="10" fill="#E5E9EE" stroke="#94A3B8" stroke-width="4"/>' +
        '<rect x="96" y="64" width="448" height="28" rx="4" fill="#1D4ED8"/>' +
        '<text x="112" y="83" fill="#FFFFFF" font-family="monospace" font-size="13" font-weight="700">NÖTR BARASI (MAVİ) · 9 HAT</text>' +
        '<rect x="96" y="114" width="448" height="170" rx="6" fill="#CBD5E1"/>' +
        /* RCD Block */
        '<rect x="112" y="130" width="116" height="138" rx="4" fill="#FFFFFF" stroke="#161D21" stroke-width="2.5"/>' +
        '<text x="124" y="154" fill="#161D21" font-family="sans-serif" font-size="13" font-weight="700">RCD 40A</text>' +
        '<text x="124" y="174" fill="#991B1B" font-family="monospace" font-size="14" font-weight="700">0,03 A · AC (~)</text>' +
        '<rect x="124" y="190" width="38" height="24" rx="3" fill="#DDFE52" stroke="#161D21" stroke-width="2"/>' +
        '<text x="138" y="207" fill="#161D21" font-family="monospace" font-size="13" font-weight="700">T</text>' +
        '<rect x="172" y="190" width="42" height="58" rx="4" fill="#161D21"/>' +
        /* MCBs */
        '<g fill="#FFFFFF" stroke="#334155" stroke-width="2">' +
        '<rect x="240" y="130" width="44" height="138" rx="3"/><rect x="290" y="130" width="44" height="138" rx="3"/>' +
        '<rect x="340" y="130" width="44" height="138" rx="3"/><rect x="390" y="130" width="44" height="138" rx="3"/>' +
        '<rect x="440" y="130" width="44" height="138" rx="3"/><rect x="490" y="130" width="44" height="138" rx="3"/>' +
        '</g>' +
        '<g fill="#161D21" font-family="monospace" font-size="11" font-weight="700">' +
        '<text x="250" y="156">B16</text><text x="300" y="156">B16</text><text x="350" y="156">B16</text>' +
        '<text x="400" y="156">B10</text><text x="450" y="156">B10</text><text x="500" y="156">B20</text>' +
        '</g>' +
        (marked
          ? '<rect x="106" y="124" width="128" height="150" rx="8" fill="none" stroke="#DDFE52" stroke-width="4" stroke-dasharray="8 5"/>' +
            '<rect x="252" y="294" width="292" height="54" rx="6" fill="#161D21" stroke="#DDFE52" stroke-width="2"/>' +
            '<text x="266" y="317" fill="#DDFE52" font-family="sans-serif" font-size="13" font-weight="700">F-02 · AC Tipi (~) Sembolü</text>' +
            '<text x="266" y="336" fill="#FFFFFF" font-family="sans-serif" font-size="12">İnverter yük kanıtı yok · Teyit gerek</text>'
          : '') +
        '</svg>'
      );
    }

    if (scene === 'earth_21ohm') {
      return (
        '<svg viewBox="0 0 640 400" role="img" aria-label="Topraklama ölçümü 21 Ohm Pratik B kanıt görseli">' +
        '<rect width="640" height="400" fill="#1B2429"/>' +
        '<rect x="130" y="36" width="380" height="328" rx="18" fill="#222C32" stroke="#64748B" stroke-width="4"/>' +
        '<rect x="164" y="72" width="312" height="142" rx="10" fill="#E9EEF2" stroke="#161D21" stroke-width="3"/>' +
        '<text x="184" y="104" fill="#475569" font-family="sans-serif" font-size="13" font-weight="700">TOPRAKLAMA ÖLÇÜMÜ</text>' +
        '<text x="184" y="168" fill="#161D21" font-family="monospace" font-size="56" font-weight="700">21 Ω</text>' +
        '<text x="184" y="198" fill="#92400E" font-family="monospace" font-size="14" font-weight="700">YÖNTEM: PRATİK/B</text>' +
        '<circle cx="230" cy="288" r="24" fill="#DDFE52" stroke="#161D21" stroke-width="2.5"/>' +
        '<text x="230" y="293" text-anchor="middle" fill="#161D21" font-family="sans-serif" font-size="12" font-weight="700">TEST</text>' +
        '<rect x="284" y="266" width="184" height="44" rx="8" fill="#161D21" stroke="#475569" stroke-width="2"/>' +
        '<text x="376" y="293" text-anchor="middle" fill="#E2E8F0" font-family="monospace" font-size="13">K1 · ÖRNEK KAYIT</text>' +
        (marked
          ? '<rect x="158" y="66" width="324" height="154" rx="12" fill="none" stroke="#DDFE52" stroke-width="4" stroke-dasharray="8 5"/>'
          : '') +
        '</svg>'
      );
    }

    if (scene === 'unreadable_blur') {
      return (
        '<svg viewBox="0 0 640 400" role="img" aria-label="Düşük ışık nedeniyle okunamayan sayaç topraklama çekimi">' +
        '<rect width="640" height="400" fill="#12171A"/>' +
        '<g opacity="0.35">' +
        '<rect x="140" y="70" width="360" height="250" rx="12" fill="#334155"/>' +
        '<line x1="170" y1="140" x2="470" y2="155" stroke="#64748B" stroke-width="18"/>' +
        '<line x1="180" y1="210" x2="450" y2="230" stroke="#475569" stroke-width="14"/>' +
        '</g>' +
        '<rect x="120" y="148" width="400" height="104" rx="10" fill="#161D21" stroke="#F87171" stroke-width="2.5"/>' +
        '<text x="320" y="188" text-anchor="middle" fill="#FCA5A5" font-family="sans-serif" font-size="18" font-weight="700">OKUNAMAYAN KANIT GÖRSELİ</text>' +
        '<text x="320" y="216" text-anchor="middle" fill="#E2E8F0" font-family="sans-serif" font-size="13">Düşük ışık / hareket bulanıklığı · Teyidi kapatmaz</text>' +
        '<text x="320" y="236" text-anchor="middle" fill="#DDFE52" font-family="monospace" font-size="12">Flaş açıp yeniden çekim yapın</text>' +
        '</svg>'
      );
    }

    /* Default: kitchen_sockets (Plan 4 / Saha 3) */
    return (
      '<svg viewBox="0 0 640 400" role="img" aria-label="Mutfak kuzey duvarı priz grubu Plan 4 Saha 3 kanıt görseli">' +
      '<rect width="640" height="400" fill="#E9EEF2"/>' +
      '<rect x="0" y="268" width="640" height="132" fill="#CBD5E1"/>' +
      '<line x1="0" y1="268" x2="640" y2="268" stroke="#64748B" stroke-width="3"/>' +
      /* Wall tiles */
      '<g stroke="#CBD5E1" stroke-width="1.5">' +
      '<line x1="0" y1="90" x2="640" y2="90"/><line x1="0" y1="180" x2="640" y2="180"/>' +
      '<line x1="160" y1="0" x2="160" y2="268"/><line x1="320" y1="0" x2="320" y2="268"/><line x1="480" y1="0" x2="480" y2="268"/>' +
      '</g>' +
      /* 3 visible Schuko sockets */
      '<g>' +
      '<rect x="108" y="148" width="64" height="64" rx="8" fill="#FFFFFF" stroke="#161D21" stroke-width="3"/><circle cx="140" cy="180" r="18" fill="#F1F5F9" stroke="#334155" stroke-width="2"/><circle cx="132" cy="180" r="3" fill="#161D21"/><circle cx="148" cy="180" r="3" fill="#161D21"/>' +
      '<rect x="248" y="148" width="64" height="64" rx="8" fill="#FFFFFF" stroke="#161D21" stroke-width="3"/><circle cx="280" cy="180" r="18" fill="#F1F5F9" stroke="#334155" stroke-width="2"/><circle cx="272" cy="180" r="3" fill="#161D21"/><circle cx="288" cy="180" r="3" fill="#161D21"/>' +
      '<rect x="388" y="148" width="64" height="64" rx="8" fill="#FFFFFF" stroke="#161D21" stroke-width="3"/><circle cx="420" cy="180" r="18" fill="#F1F5F9" stroke="#334155" stroke-width="2"/><circle cx="412" cy="180" r="3" fill="#161D21"/><circle cx="428" cy="180" r="3" fill="#161D21"/>' +
      '</g>' +
      (marked
        ? '<rect x="518" y="144" width="72" height="72" rx="10" fill="rgba(22,29,33,0.10)" stroke="#991B1B" stroke-width="3.5" stroke-dasharray="8 5"/>' +
          '<text x="554" y="186" text-anchor="middle" fill="#991B1B" font-family="monospace" font-size="24" font-weight="700">?</text>' +
          '<rect x="24" y="294" width="592" height="76" rx="8" fill="#161D21" stroke="#DDFE52" stroke-width="2"/>' +
          '<text x="42" y="324" fill="#DDFE52" font-family="sans-serif" font-size="14" font-weight="700">F-01 · Priz Grubu · Plan 4 / Saha 3 (Eksik)</text>' +
          '<text x="42" y="350" fill="#FFFFFF" font-family="sans-serif" font-size="13">Sahada 3 priz görüldü. 4. nokta duvar/dolap arkasında teyit bekliyor.</text>'
        : '') +
      '</svg>'
    );
  }

  function renderEvidenceVisual(item, layer, finding) {
    if (item && item.dataUrl) {
      const marked = layer === 'marked';
      const label = finding ? (finding.id + ' · ' + finding.title) : (item.shortLabel || 'Gerçek Saha Fotoğrafı');
      const hashLine = item.sha256 ? ('SHA-256: ' + item.sha256.slice(0, 16) + '...') : 'Yerel Kanıt';
      return (
        '<div class="evidence-photo-wrap">' +
        '<img src="' + item.dataUrl + '" alt="' + label + '">' +
        (marked
          ? '<svg class="evidence-overlay-svg" viewBox="0 0 640 400" preserveAspectRatio="none" aria-hidden="true">' +
            '<rect x="20" y="20" width="600" height="270" rx="8" fill="none" stroke="#DDFE52" stroke-width="3" stroke-dasharray="10 6"/>' +
            '<rect x="20" y="308" width="600" height="72" rx="8" fill="rgba(22,29,33,0.88)" stroke="#DDFE52" stroke-width="2"/>' +
            '<text x="36" y="336" fill="#DDFE52" font-family="sans-serif" font-size="14" font-weight="700">' + label + '</text>' +
            '<text x="36" y="362" fill="#E2E8F0" font-family="monospace" font-size="12">' + hashLine + ' · İşaretli katman</text>' +
            '</svg>'
          : '') +
        '</div>'
      );
    }
    return renderEvidenceSvg(item ? item.scene : 'kitchen_sockets', layer);
  }

  function compressImageFile(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onerror = () => reject(new Error('Dosya okunamadı.'));
      reader.onload = () => {
        const img = new Image();
        img.onerror = () => resolve(reader.result);
        img.onload = () => {
          const maxDim = 1280;
          let w = img.width;
          let h = img.height;
          if (w > maxDim || h > maxDim) {
            const ratio = Math.min(maxDim / w, maxDim / h);
            w = Math.round(w * ratio);
            h = Math.round(h * ratio);
          }
          const canvas = document.createElement('canvas');
          canvas.width = w;
          canvas.height = h;
          const ctx = canvas.getContext('2d');
          ctx.drawImage(img, 0, 0, w, h);
          resolve(canvas.toDataURL('image/jpeg', 0.84));
        };
        img.src = reader.result;
      };
      reader.readAsDataURL(file);
    });
  }

  function render(container, state, announce) {
    if (state.sim.loading) {
      container.innerHTML =
        '<div class="card"><div class="skeleton-box" role="status">Kanıtlar ve saha ölçümleri yükleniyor...</div></div>';
      return;
    }

    const activeEv = state.evidences.find(e => e.id === state.selectedEvidenceId) || state.evidences[0] || null;
    const pending = state.pendingCapture;
    const displayItem = pending || activeEv;
    const linkedFinding = displayItem ? state.findings.find(f => f.id === displayItem.findingId) : null;
    const previewScene = displayItem ? (displayItem.dataUrl ? 'uploaded_photo' : displayItem.scene) : null;
    const previewLabel = pending ? pending.shortLabel + ' (Önizleme · Henüz kaydedilmedi)' : (activeEv ? activeEv.shortLabel : 'Kanıt yok');
    const activeHash = displayItem && displayItem.sha256 ? displayItem.sha256 : null;
    const apiStatus = window.SahaApiAdapter ? window.SahaApiAdapter.getStatus() : { label: 'Yerel Mod' };

    let stageHtml = '';
    if (!previewScene) {
      stageHtml =
        '<div class="card" style="text-align:center;padding:32px 16px;">' +
        '<h3>Henüz kanıt görseli eklenmedi</h3>' +
        '<p class="muted">İlk saha kanıtını hemen çekerek incelemeyi bu cihazda başlatın.</p>' +
        '<div class="btn-row" style="justify-content:center;margin-top:12px;">' +
        '<button type="button" class="btn btn-primary" data-action="stage-clean">İlk kanıtı ekle (Net çekim)</button>' +
        '</div></div>';
    } else {
      stageHtml =
        '<div class="evidence-stage">' +
        '<div class="evidence-stage-bar">' +
        '<div style="min-width:0;flex:1;">' +
        '<strong class="ellipsis" title="' + (pending ? pending.filename : activeEv.filename) + '">' + previewLabel + '</strong>' +
        '<span class="ellipsis" style="font-size:12px;color:#CBD5E1;font-family:var(--font-mono);" title="' + (pending ? pending.filename : activeEv.filename) + '">' + (pending ? pending.filename : activeEv.filename) + '</span>' +
        (activeHash ? '<span class="hash-chip" style="margin-top:4px;">SHA-256: ' + activeHash.slice(0, 16) + '...</span>' : '') +
        '</div>' +
        '<div class="btn-row">' +
        '<button type="button" class="btn btn-sm ' + (state.evidenceLayer === 'original' ? 'btn-primary' : 'btn-dark') + '" data-action="layer-original" aria-pressed="' + (state.evidenceLayer === 'original') + '">Orijinal</button>' +
        '<button type="button" class="btn btn-sm ' + (state.evidenceLayer === 'marked' ? 'btn-primary' : 'btn-dark') + '" data-action="layer-marked" aria-pressed="' + (state.evidenceLayer === 'marked') + '">İşaretli</button>' +
        '</div>' +
        '</div>' +
        '<div class="evidence-frame">' + renderEvidenceVisual(displayItem, state.evidenceLayer, linkedFinding) + '</div>' +
        (pending
          ? '<div class="banner banner-warn" style="margin-top:10px;">' +
            '<span><strong>Çekim incelemesi:</strong> Otomatik kabul kapalıdır. Görüntüyü saklayın veya tekrar deneyin.</span>' +
            '<div class="btn-row">' +
            '<button type="button" class="btn btn-sm btn-primary" data-action="save-capture">Sakla</button>' +
            '<button type="button" class="btn btn-sm" data-action="discard-capture">Tekrar dene</button>' +
            '</div></div>'
          : (!activeEv.readable
            ? '<div class="banner banner-danger" style="margin-top:10px;">' +
              '<span><strong>Okunamayan kanıt:</strong> Bu çekim ilgili teyidi kapatmaz.</span>' +
              '<button type="button" class="btn btn-sm btn-primary" data-action="retake-active" data-finding="' + activeEv.findingId + '">Tekrar çek</button></div>'
            : '')) +
        '</div>';
    }

    const evStripHtml = state.evidences.length
      ? '<div class="card"><div class="card-head"><h2>Kanıt Geçmişi (' + state.evidences.length + ')</h2><span class="badge badge-neutral">Yerel Kayıt</span></div>' +
        '<div class="evidence-strip">' +
        state.evidences.map(ev =>
          '<button type="button" class="evidence-thumb" data-select-ev="' + ev.id + '" aria-pressed="' + (ev.id === state.selectedEvidenceId) + '">' +
          '<span class="ellipsis" style="font-weight:700;" title="' + ev.filename + '">' + ev.shortLabel + '</span>' +
          '<span class="ellipsis mono" style="font-size:11px;color:var(--muted);" title="' + ev.filename + '">' + ev.filename + '</span>' +
          '<div class="btn-row">' +
          '<span class="badge ' + (ev.readable ? 'badge-ok' : 'badge-danger') + '">' + (ev.readable ? 'Okunabilir' : 'Okunamıyor') + '</span>' +
          '<span class="badge badge-neutral">' + ev.findingId + '</span>' +
          '</div></button>'
        ).join('') +
        '</div></div>'
      : '';

    const measListHtml = state.measurements.map(m =>
      '<div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;padding:8px 0;border-bottom:1px solid var(--border);">' +
      '<div><strong>' + m.label + '</strong><div class="muted" style="font-size:12px;">' + m.method + ' · ' + m.findingId + '</div></div>' +
      '<div class="mono" style="font-size:20px;font-weight:700;">' + m.value + ' ' + m.unit + '</div>' +
      '</div>'
    ).join('');

    container.innerHTML =
      '<div class="saha-grid">' +
      '<div style="display:grid;gap:16px;min-width:0;">' +
      stageHtml +
      '<div class="upload-zone">' +
      '<div style="min-width:0;flex:1;">' +
      '<strong style="font-size:14px;">Gerçek Kamera / Fotoğraf Yükle (' + state.selectedFindingId + ')</strong>' +
      '<div class="muted" style="font-size:12.5px;">Yüklenen görüntü SHA-256 kanıt özetiyle önizlemeye alınır · ' + apiStatus.label + '</div>' +
      '</div>' +
      '<div class="btn-row">' +
      '<input id="realPhotoInput" type="file" accept="image/*" capture="environment" class="sr-only">' +
      '<label for="realPhotoInput" class="btn btn-sm btn-primary" role="button" tabindex="0">Kamera / Dosya seç</label>' +
      '<button type="button" class="btn btn-sm" data-action="run-ai-preview">AI analizi (Önizleme)</button>' +
      '</div>' +
      '</div>' +
      (state.lastAiNotice
        ? '<div class="banner banner-warn"><span><strong>' + state.lastAiNotice.title + ':</strong> ' + state.lastAiNotice.body + '</span></div>'
        : '') +
      '<div class="capture-bar-mobile">' +
      '<button type="button" class="btn btn-primary" data-action="stage-clean">Fotoğraf al</button>' +
      '<button type="button" class="btn" data-action="stage-blur">Bulanık çekim dene</button>' +
      '<button type="button" class="btn btn-dark" data-action="goto-rapor">Raporu aç</button>' +
      '</div>' +
      evStripHtml +
      '</div>' +
      '<div style="display:grid;gap:16px;min-width:0;">' +
      '<div class="card">' +
      '<div class="card-head"><h2>Hızlı Ölçüm Kaydı</h2><span class="badge badge-info">Değer + Birim</span></div>' +
      '<form id="quickMeasForm" style="display:grid;gap:10px;">' +
      '<div class="field"><label for="qmLabel">Ölçüm adı</label><input id="qmLabel" type="text" placeholder="Örnek: Topraklama direnci" value="Topraklama direnci"></div>' +
      '<div style="display:grid;grid-template-columns:1fr 110px;gap:8px;">' +
      '<div class="field"><label for="qmVal">Değer</label><input id="qmVal" type="text" class="mono" placeholder="21"></div>' +
      '<div class="field"><label for="qmUnit">Birim</label><select id="qmUnit"><option value="Ω">Ω</option><option value="MΩ">MΩ</option><option value="A">A</option><option value="ms">ms</option><option value="V">V</option></select></div>' +
      '</div>' +
      '<div class="field"><label for="qmMethod">Yöntem / Not</label><input id="qmMethod" type="text" placeholder="Örnek: Pratik/B"></div>' +
      '<button type="submit" class="btn btn-primary">Ölçümü kaydet</button>' +
      '</form>' +
      '<div style="margin-top:12px;">' + measListHtml + '</div>' +
      '</div>' +
      '<div class="card">' +
      '<div class="card-head"><h2>Ses Notu ve Kısa Gözlem</h2><span class="badge badge-neutral">Uzun metin zorunlu değil</span></div>' +
      '<div class="btn-row" style="margin-bottom:10px;">' +
      '<button type="button" class="btn btn-sm" data-action="sim-voice">Ses notu ekle (Örnek)</button>' +
      '<button type="button" class="btn btn-sm" data-action="open-finding-modal">+ Bulgu ekle</button>' +
      '</div>' +
      '<form id="quickNoteForm" style="display:grid;gap:8px;">' +
      '<div class="field"><label for="qnText">Kısa saha notu (' + state.selectedFindingId + ')</label><input id="qnText" type="text" placeholder="Örnek: 4. priz dolap arkasında teyit edilecek"></div>' +
      '<button type="submit" class="btn btn-sm btn-dark">Notu bağla</button>' +
      '</form>' +
      '<div style="margin-top:10px;display:grid;gap:6px;">' +
      state.voiceNotes.map(v => '<div class="stat-tile"><span class="mono" style="font-size:12px;font-weight:700;">Ses ' + v.duration + ' · ' + v.findingId + '</span><div style="font-size:13px;margin-top:2px;">' + v.transcript + '</div></div>').join('') +
      '</div>' +
      '</div>' +
      '</div>' +
      '</div>';

    /* Bind events */
    container.querySelectorAll('[data-action="stage-clean"]').forEach(b => b.addEventListener('click', () => {
      window.SahaModel.stageCapture('clean', state.selectedFindingId);
      announce('Örnek çekim önizlemeye alındı. Kaydetmek için Sakla düğmesine basın.');
    }));
    container.querySelectorAll('[data-action="retake-active"]').forEach(b => b.addEventListener('click', () => {
      window.SahaModel.stageCapture('clean', b.dataset.finding || state.selectedFindingId);
      announce('İlgili bulgu için yeni çekim önizlemeye alındı. Sakla ile güncelleyin.');
    }));
    container.querySelectorAll('[data-action="stage-blur"]').forEach(b => b.addEventListener('click', () => {
      window.SahaModel.stageCapture('unreadable', state.selectedFindingId);
      announce('Okunamayan çekim önizlemeye alındı.');
    }));
    container.querySelectorAll('[data-action="save-capture"]').forEach(b => b.addEventListener('click', () => {
      const saved = window.SahaModel.savePendingCapture();
      if (saved) announce('Kanıt yerel olarak saklandı: ' + saved.shortLabel);
    }));
    container.querySelectorAll('[data-action="discard-capture"]').forEach(b => b.addEventListener('click', () => {
      window.SahaModel.discardCapture();
      announce('Önizleme iptal edildi; tekrar çekebilirsiniz.');
    }));
    container.querySelectorAll('[data-action="layer-original"]').forEach(b => b.addEventListener('click', () => window.SahaModel.setEvidenceLayer('original')));
    container.querySelectorAll('[data-action="layer-marked"]').forEach(b => b.addEventListener('click', () => window.SahaModel.setEvidenceLayer('marked')));
    container.querySelectorAll('[data-action="goto-rapor"]').forEach(b => b.addEventListener('click', () => window.SahaModel.setView('rapor')));
    container.querySelectorAll('[data-select-ev]').forEach(b => b.addEventListener('click', () => window.SahaModel.selectEvidence(b.dataset.selectEv)));

    const mForm = container.querySelector('#quickMeasForm');
    if (mForm) {
      mForm.addEventListener('submit', e => {
        e.preventDefault();
        const res = window.SahaModel.addMeasurement(
          container.querySelector('#qmLabel').value,
          container.querySelector('#qmVal').value,
          container.querySelector('#qmUnit').value,
          container.querySelector('#qmMethod').value
        );
        if (res) announce('Ölçüm kaydedildi: ' + res.value + ' ' + res.unit);
      });
    }

    const nForm = container.querySelector('#quickNoteForm');
    if (nForm) {
      nForm.addEventListener('submit', e => {
        e.preventDefault();
        const input = container.querySelector('#qnText');
        if (window.SahaModel.addNoteToFinding(state.selectedFindingId, input.value)) {
          announce('Not bulguya eklendi.');
        }
      });
    }

    const realInput = container.querySelector('#realPhotoInput');
    if (realInput) {
      realInput.addEventListener('change', async () => {
        const file = realInput.files && realInput.files[0];
        if (!file) return;
        try {
          const buf = await file.arrayBuffer();
          const sha256 = window.SahaApiAdapter ? await window.SahaApiAdapter.computeSha256Hex(buf) : null;
          const dataUrl = await compressImageFile(file);
          window.SahaModel.stageUploadedCapture({
            dataUrl,
            filename: file.name,
            sha256,
            findingId: state.selectedFindingId
          });
          announce('Gerçek fotoğraf önizlemeye alındı ve SHA-256 hesaplandı. Kaydetmek için Sakla düğmesine basın.');
        } catch (err) {
          announce('Fotoğraf yüklenirken hata oluştu.');
        }
      });
    }

    container.querySelectorAll('[data-action="run-ai-preview"]').forEach(b => b.addEventListener('click', async () => {
      if (!window.SahaApiAdapter) return;
      const target = state.pendingCapture || state.evidences.find(e => e.id === state.selectedEvidenceId) || state.evidences[0];
      if (!target) {
        announce('Önce bir kanıt görseli seçin veya yükleyin.');
        return;
      }
      try {
        const res = await window.SahaApiAdapter.analyzeEvidence({
          findingId: target.findingId,
          filename: target.filename,
          sha256: target.sha256 || 'ornek-veri',
          imageDataUrl: target.dataUrl || null
        });
        window.SahaModel.setLastAiNotice({
          title: 'Oracle + NVIDIA Vision Hazırlık Kontratı',
          body: res.summary + ' ' + res.k1Reminder
        });
        announce('AI analiz kontratı önizlendi.');
      } catch (err) {
        window.SahaModel.setLastAiNotice({
          title: 'Analiz bağlantısı hatası',
          body: err.message
        });
      }
    }));

    container.querySelectorAll('[data-action="sim-voice"]').forEach(b => b.addEventListener('click', () => {
      const added = window.SahaModel.addVoiceNote('Kısa ses kaydı: Pano kapağı açık, AC tipi 30 mA röle doğrulandı.');
      if (added) announce('Örnek ses notu eklendi.');
    }));
  }

  return { render, renderEvidenceSvg, renderEvidenceVisual };
})();

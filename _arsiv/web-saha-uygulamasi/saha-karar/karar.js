/* Saha Karar · Karar / İnceleme Modülü (1440px 3 Sütun Master-Detail) */
window.SahaKarar = (function () {
  function sevBadge(sev) {
    if (sev === 'kritik') return '<span class="badge badge-danger">Kritik</span>';
    if (sev === 'minor') return '<span class="badge badge-info">Minör</span>';
    return '<span class="badge badge-warn">Majör</span>';
  }

  function render(container, state, announce, openFindingModal) {
    const decision = window.SahaModel.computeDecision(state);
    const k1 = window.SahaModel.getK1Summary(state);
    const openConfs = window.SahaModel.getOpenConfirmations(state);
    const selected = state.findings.find(f => f.id === state.selectedFindingId) || state.findings[0];
    const linkedEv = selected && selected.evidenceId
      ? state.evidences.find(e => e.id === selected.evidenceId)
      : state.evidences[0] || null;

    const listHtml = state.findings.map(f =>
      '<button type="button" class="finding-row" data-karar-fid="' + f.id + '" aria-selected="' + (selected && f.id === selected.id) + '">' +
      '<div style="display:flex;justify-content:space-between;gap:6px;align-items:center;">' +
      '<span class="mono" style="font-weight:700;font-size:13px;">' + f.id + '</span>' +
      sevBadge(f.severity) +
      '</div>' +
      '<strong style="font-size:14px;">' + f.title + '</strong>' +
      '<div class="btn-row">' +
      '<span class="badge ' + (f.confirmStatus === 'Teyit edildi' ? 'badge-ok' : 'badge-warn') + '">' + f.confirmStatus + '</span>' +
      (f.methodTag && f.methodTag !== f.confirmStatus ? '<span class="badge badge-neutral">' + f.methodTag + '</span>' : '') +
      '</div>' +
      '</button>'
    ).join('');

    const k1Html = state.k1Checklist.map(item => {
      const done = state.k1Scenario === 'tam' ? true : item.done;
      return (
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 0;border-bottom:1px solid var(--border);">' +
        '<label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer;font-size:13.5px;min-width:0;flex:1;">' +
        '<input type="checkbox" data-k1-toggle="' + item.id + '"' + (done ? ' checked' : '') + ' style="width:18px;height:18px;margin-top:2px;flex-shrink:0;accent-color:var(--graphite);">' +
        '<span>' + item.label + '</span>' +
        '</label>' +
        (!done
          ? '<button type="button" class="btn btn-sm" data-focus-finding="' + item.findingId + '" style="min-height:36px;padding:0 8px;font-size:12px;">Kanıta git</button>'
          : '<span class="badge badge-ok">Tamam</span>') +
        '</div>'
      );
    }).join('');

    const versionsHtml = linkedEv && linkedEv.versions
      ? linkedEv.versions.map(v =>
          '<div style="display:flex;justify-content:space-between;gap:8px;font-size:12.5px;padding:6px 0;border-bottom:1px solid var(--border);">' +
          '<div><strong>' + v.ver + '</strong> · <span class="muted">' + v.note + '</span></div>' +
          '<span class="mono muted">' + v.time + '</span>' +
          '</div>'
        ).join('')
      : '<p class="muted" style="margin:0;">Kanıt sürüm geçmişi yok.</p>';

    const notesHtml = selected && selected.notes.length
      ? selected.notes.map(n => '<li style="margin-bottom:4px;">' + n + '</li>').join('')
      : '<li class="muted">Henüz ek not girilmedi.</li>';

    container.innerHTML =
      '<div class="karar-grid">' +
      /* Left Column (280px): Finding Queue */
      '<div class="card">' +
      '<div class="card-head"><h2>Bulgular (' + state.findings.length + ')</h2><button type="button" class="btn btn-sm btn-primary" data-action="karar-add-finding">+ Ekle</button></div>' +
      '<div class="finding-list" role="listbox" aria-label="Bulgu listesi">' + listHtml + '</div>' +
      '</div>' +

      /* Center Column (flexible): Evidence + Versions + Rationale */
      '<div style="display:grid;gap:16px;min-width:0;">' +
      '<div class="card">' +
      '<div class="card-head">' +
      '<div style="min-width:0;flex:1;">' +
      '<h2>' + (selected ? selected.id + ' · ' + selected.title : 'Bulgu seçin') + '</h2>' +
      '<span class="muted">' + (selected ? selected.room + ' · Fark türü: ' + selected.diffType : '') + '</span>' +
      '</div>' +
      (selected ? sevBadge(selected.severity) : '') +
      '</div>' +
      (linkedEv
        ? '<div class="evidence-stage" style="margin-bottom:14px;">' +
          '<div class="evidence-stage-bar">' +
          '<div style="min-width:0;flex:1;">' +
          '<strong class="ellipsis" title="' + linkedEv.filename + '">' + linkedEv.shortLabel + '</strong>' +
          '<span class="ellipsis mono" style="font-size:11.5px;color:#CBD5E1;" title="' + linkedEv.filename + '">' + linkedEv.filename + '</span>' +
          (linkedEv.sha256 ? '<span class="hash-chip" style="margin-top:4px;">SHA-256: ' + linkedEv.sha256.slice(0, 16) + '...</span>' : '') +
          '</div>' +
          '<div class="btn-row">' +
          '<button type="button" class="btn btn-sm ' + (state.evidenceLayer === 'original' ? 'btn-primary' : 'btn-dark') + '" data-k-layer="original">Orijinal</button>' +
          '<button type="button" class="btn btn-sm ' + (state.evidenceLayer === 'marked' ? 'btn-primary' : 'btn-dark') + '" data-k-layer="marked">İşaretli</button>' +
          '<button type="button" class="btn btn-sm btn-dark" data-k-zoom="' + (state.evidenceZoom > 1 ? 1 : 1.35) + '">' + (state.evidenceZoom > 1 ? '100%' : '135%') + '</button>' +
          '</div></div>' +
          '<div class="evidence-frame" style="overflow:auto;">' +
          '<div style="width:100%;height:100%;transform:scale(' + state.evidenceZoom + ');transform-origin:center;">' +
          window.SahaCapture.renderEvidenceVisual(linkedEv, state.evidenceLayer, selected) +
          '</div></div>' +
          (!linkedEv.readable
            ? '<div class="banner banner-danger" style="margin-top:10px;"><span><strong>Okunamayan kanıt:</strong> Bu görsel teyidi kapatmaz.</span>' +
              '<button type="button" class="btn btn-sm btn-primary" data-action="karar-retake" data-finding="' + selected.id + '">Saha ekranında tekrar çek</button></div>'
            : '') +
          '</div>'
        : '<div class="banner banner-warn" style="margin-bottom:14px;"><span>Bu bulguya bağlı kanıt görseli yok.</span></div>') +
      (selected
        ? '<div style="display:grid;gap:12px;">' +
          '<div><h3>Gerekçe ve Gözlem</h3><p style="margin:4px 0 0;">' + selected.rationale + '</p></div>' +
          '<div class="stat-tile"><strong>Sonraki adım:</strong> ' + selected.nextStep + '</div>' +
          '<div><h3>Bulgu Notları</h3><ul style="margin:6px 0 0;padding-left:20px;">' + notesHtml + '</ul></div>' +
          '<form id="kararNoteForm" style="display:flex;gap:8px;flex-wrap:wrap;">' +
          '<label for="kararNoteInput" class="sr-only">Yeni bulgu notu</label>' +
          '<input id="kararNoteInput" type="text" placeholder="Bu bulguya kısa not ekle..." style="flex:1;min-width:180px;min-height:44px;padding:8px 12px;border:1px solid var(--border-strong);border-radius:8px;">' +
          '<button type="submit" class="btn btn-sm btn-dark">Not ekle</button>' +
          '</form>' +
          '<div><h3>Kanıt Sürüm Geçmişi</h3>' + versionsHtml + '</div>' +
          '</div>'
        : '') +
      '</div>' +
      '</div>' +

      /* Right Column (320px): Decision, K1 Package & Next Action */
      '<aside style="display:grid;gap:16px;min-width:0;" aria-label="Karar ve K1 özeti">' +
      '<div class="card">' +
      '<div class="card-head"><h2>Karar Durumu</h2><span class="badge ' + decision.badgeClass + '">' + decision.code + '</span></div>' +
      '<div class="banner ' + decision.bannerClass + '" style="margin-bottom:12px;"><div><strong>' + decision.headline + '</strong><div style="font-size:13px;margin-top:4px;">' + decision.detail + '</div></div></div>' +
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px;">' +
      '<div class="stat-tile"><div class="stat-label">K1 Paketi</div><div class="stat-value mono">' + k1.doneCount + '/' + k1.total + '</div></div>' +
      '<div class="stat-tile"><div class="stat-label">Açık Teyit</div><div class="stat-value mono">' + openConfs.length + '</div></div>' +
      '</div>' +
      '<div class="btn-row">' +
      '<button type="button" class="btn btn-primary" style="width:100%;" data-action="karar-to-rapor">Raporu üret ve indir</button>' +
      '</div>' +
      '</div>' +

      '<div class="card">' +
      '<div class="card-head"><h2>K1 Ölçüm Paketi</h2><span class="badge ' + (k1.complete ? 'badge-ok' : 'badge-danger') + '">' + (k1.complete ? 'Tam' : 'Eksik') + '</span></div>' +
      '<p class="muted" style="margin:0 0 8px;font-size:12.5px;">K1 ölçümleri ile plan-saha teyitleri bağımsızdır. Eksik kaleme tıklayıp ilgili kanıta gidebilirsiniz.</p>' +
      k1Html +
      '</div>' +
      '</aside>' +
      '</div>';

    /* Events */
    container.querySelectorAll('[data-karar-fid]').forEach(btn => {
      btn.addEventListener('click', () => {
        window.SahaModel.selectFinding(btn.dataset.kararFid);
        announce('Bulgu seçildi: ' + btn.dataset.kararFid);
      });
    });

    container.querySelectorAll('[data-k1-toggle]').forEach(chk => {
      chk.addEventListener('change', () => {
        window.SahaModel.toggleK1Item(chk.dataset.k1Toggle);
        announce('K1 ölçüm kalemi güncellendi.');
      });
    });

    container.querySelectorAll('[data-focus-finding]').forEach(btn => {
      btn.addEventListener('click', () => {
        window.SahaModel.selectFinding(btn.dataset.focusFinding);
        announce('İlgili bulgu kanıtına odaklanıldı: ' + btn.dataset.focusFinding);
      });
    });

    container.querySelectorAll('[data-k-layer]').forEach(btn => {
      btn.addEventListener('click', () => window.SahaModel.setEvidenceLayer(btn.dataset.kLayer));
    });

    container.querySelectorAll('[data-k-zoom]').forEach(btn => {
      btn.addEventListener('click', () => window.SahaModel.setEvidenceZoom(btn.dataset.kZoom));
    });

    const addBtn = container.querySelector('[data-action="karar-add-finding"]');
    if (addBtn) addBtn.addEventListener('click', () => openFindingModal(addBtn));

    const retakeBtn = container.querySelector('[data-action="karar-retake"]');
    if (retakeBtn) {
      retakeBtn.addEventListener('click', () => {
        window.SahaModel.stageCapture('clean', retakeBtn.dataset.finding);
        window.SahaModel.setView('saha');
      });
    }

    const toRapor = container.querySelector('[data-action="karar-to-rapor"]');
    if (toRapor) toRapor.addEventListener('click', () => window.SahaModel.setView('rapor'));

    const nForm = container.querySelector('#kararNoteForm');
    if (nForm && selected) {
      nForm.addEventListener('submit', e => {
        e.preventDefault();
        const inp = container.querySelector('#kararNoteInput');
        if (window.SahaModel.addNoteToFinding(selected.id, inp.value)) {
          announce('Bulguya yeni not eklendi.');
        }
      });
    }
  }

  return { render };
})();

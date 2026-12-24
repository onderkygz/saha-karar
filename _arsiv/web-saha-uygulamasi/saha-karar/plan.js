/* Saha Karar · Plan-Saha Modülü (768px Tablet Öncelikli, Oransal SVG Koordinatlar) */
window.SahaPlan = (function () {
  let activeTool = 'select'; // 'select' | 'pen' | 'text' | 'measure'
  let planZoom = 1;
  let drawingStroke = null;
  let measureStart = null;
  let noticeMsg = '';

  function svgPointPercent(svgEl, evt) {
    const rect = svgEl.getBoundingClientRect();
    const x = Math.max(0, Math.min(100, ((evt.clientX - rect.left) / rect.width) * 100));
    const y = Math.max(0, Math.min(100, ((evt.clientY - rect.top) / rect.height) * 100));
    return { x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10 };
  }

  function renderPlanSvg(state) {
    const drawingsHtml = state.planDrawings.map(d => {
      if (d.type === 'pen' && d.points && d.points.length > 1) {
        const pts = d.points.map(p => (p.x * 8) + ',' + (p.y * 5)).join(' ');
        return '<polyline points="' + pts + '" fill="none" stroke="#161D21" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>';
      }
      if (d.type === 'measure' && d.x1 !== undefined) {
        const x1 = d.x1 * 8, y1 = d.y1 * 5, x2 = d.x2 * 8, y2 = d.y2 * 5;
        const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 - 8;
        return (
          '<g>' +
          '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" stroke="#1E40AF" stroke-width="3" stroke-dasharray="6 4"/>' +
          '<circle cx="' + x1 + '" cy="' + y1 + '" r="4" fill="#1E40AF"/><circle cx="' + x2 + '" cy="' + y2 + '" r="4" fill="#1E40AF"/>' +
          '<rect x="' + (mx - 66) + '" y="' + (my - 14) + '" width="132" height="20" rx="4" fill="#161D21"/>' +
          '<text x="' + mx + '" y="' + my + '" text-anchor="middle" fill="#DDFE52" font-family="monospace" font-size="11" font-weight="700">Ölçek tanımsız</text>' +
          '</g>'
        );
      }
      if (d.type === 'label') {
        const x = d.x * 8, y = d.y * 5;
        return (
          '<g>' +
          '<rect x="' + (x - 56) + '" y="' + (y - 16) + '" width="112" height="24" rx="5" fill="#161D21" stroke="#DDFE52" stroke-width="1.5"/>' +
          '<text x="' + x + '" y="' + y + '" text-anchor="middle" fill="#FFFFFF" font-family="sans-serif" font-size="11" font-weight="700">' + d.text + '</text>' +
          '</g>'
        );
      }
      return '';
    }).join('');

    const pinsHtml = state.findings.map(f => {
      const cx = f.pin.x * 8;
      const cy = f.pin.y * 5;
      const selected = f.id === state.selectedDiffId;
      const confirmed = f.confirmStatus === 'Teyit edildi';
      const fill = selected ? '#DDFE52' : (confirmed ? '#DCFCE7' : '#FEF2F2');
      const stroke = selected ? '#161D21' : (confirmed ? '#166534' : '#991B1B');
      const ink = selected ? '#161D21' : stroke;
      return (
        '<g class="plan-pin" tabindex="0" role="button" data-pin-id="' + f.id + '" aria-label="' + f.id + ' ' + f.title + ' (' + f.confirmStatus + ')">' +
        (selected ? '<circle cx="' + cx + '" cy="' + cy + '" r="26" fill="none" stroke="#161D21" stroke-width="2.5" stroke-dasharray="4 3"/>' : '') +
        '<circle cx="' + cx + '" cy="' + cy + '" r="18" fill="' + fill + '" stroke="' + stroke + '" stroke-width="3"/>' +
        '<text x="' + cx + '" y="' + (cy + 4) + '" text-anchor="middle" fill="' + ink + '" font-family="monospace" font-size="11" font-weight="700">' + f.id + '</text>' +
        '</g>'
      );
    }).join('');

    const baseLayerHtml = state.customPlanImage && state.customPlanImage.dataUrl
      ? '<rect width="800" height="500" fill="#FFFFFF"/>' +
        '<image href="' + state.customPlanImage.dataUrl + '" x="0" y="0" width="800" height="500" preserveAspectRatio="xMidYMid meet"/>' +
        '<rect x="524" y="464" width="264" height="24" rx="4" fill="rgba(22,29,33,0.82)"/>' +
        '<text x="778" y="480" text-anchor="end" fill="#DDFE52" font-family="monospace" font-size="11">Ölçek tanımsız · Yüklenen kat planı</text>'
      : '<rect width="800" height="500" fill="#FAFCFD"/>' +
        /* Architectural grid */
        '<g stroke="#E2E8F0" stroke-width="1">' +
        '<line x1="0" y1="100" x2="800" y2="100"/><line x1="0" y1="200" x2="800" y2="200"/><line x1="0" y1="300" x2="800" y2="300"/><line x1="0" y1="400" x2="800" y2="400"/>' +
        '<line x1="160" y1="0" x2="160" y2="500"/><line x1="320" y1="0" x2="320" y2="500"/><line x1="480" y1="0" x2="480" y2="500"/><line x1="640" y1="0" x2="640" y2="500"/>' +
        '</g>' +
        /* Outer walls */
        '<rect x="40" y="36" width="720" height="428" fill="#FFFFFF" stroke="#161D21" stroke-width="5"/>' +
        /* Rooms: Hol / Pano (top-left), Mutfak (top-right), Banyo (bottom-left), Salon (bottom-right) */
        '<line x1="340" y1="36" x2="340" y2="464" stroke="#161D21" stroke-width="4"/>' +
        '<line x1="40" y1="260" x2="760" y2="260" stroke="#161D21" stroke-width="4"/>' +
        /* Room labels */
        '<g fill="#475569" font-family="sans-serif" font-size="14" font-weight="700">' +
        '<text x="64" y="68">HOL · DAİRE PANOSU</text>' +
        '<text x="368" y="68">MUTFAK · KUZEY DUVARI</text>' +
        '<text x="64" y="294">BİNA GİRİŞİ / SAYAÇ HATTI</text>' +
        '<text x="368" y="294">SALON · PRİZ LİNYESİ</text>' +
        '</g>' +
        /* Plan symbols for 4 planned sockets in Kitchen */
        '<g stroke="#334155" stroke-width="2" fill="#F8FAFC">' +
        '<rect x="440" y="138" width="16" height="16" rx="3"/><rect x="500" y="138" width="16" height="16" rx="3"/>' +
        '<rect x="560" y="138" width="16" height="16" rx="3"/><rect x="620" y="138" width="16" height="16" rx="3" stroke="#991B1B" stroke-dasharray="3 2"/>' +
        '</g>' +
        '<text x="440" y="128" fill="#475569" font-family="monospace" font-size="11">Plan: 4 priz · Saha: 3 priz</text>' +
        '<text x="748" y="452" text-anchor="end" fill="#64748B" font-family="monospace" font-size="11">Ölçek tanımsız · Oransal koordinat</text>';

    return (
      '<svg id="planSvg" class="plan-svg" viewBox="0 0 800 500" style="transform:scale(' + planZoom + ');transform-origin:top left;" role="img" aria-label="Kat planı ve fark işaretleri">' +
      baseLayerHtml +
      drawingsHtml +
      pinsHtml +
      '</svg>'
    );
  }

  function render(container, state, announce) {
    const selected = state.findings.find(f => f.id === state.selectedDiffId) || state.findings[0];

    const listHtml = state.findings.map(f => {
      const confBadge = f.confirmStatus === 'Teyit edildi' ? 'badge-ok' : 'badge-warn';
      return (
        '<button type="button" class="diff-item" data-diff-id="' + f.id + '" aria-selected="' + (f.id === selected.id) + '">' +
        '<div style="display:flex;justify-content:space-between;gap:8px;align-items:center;">' +
        '<strong class="mono">' + f.id + ' · ' + f.title + '</strong>' +
        '</div>' +
        '<div class="btn-row">' +
        '<span class="badge badge-info">Fark: ' + f.diffType + '</span>' +
        '<span class="badge ' + confBadge + '">' + f.confirmStatus + '</span>' +
        (f.methodTag && f.methodTag !== f.confirmStatus ? '<span class="badge badge-neutral">' + f.methodTag + '</span>' : '') +
        '</div>' +
        '</button>'
      );
    }).join('');

    container.innerHTML =
      '<div class="plan-layout">' +
      '<div class="card">' +
      '<div class="card-head"><h2>Plan-Saha Katmanı (Örnek Ev)</h2><span class="badge badge-neutral">Otomatik uygunluk yok · Teyit esaslı</span></div>' +
      '<div class="plan-toolbar">' +
      '<div class="btn-row" role="toolbar" aria-label="Plan işaretleme araçları">' +
      '<button type="button" class="btn btn-sm ' + (activeTool === 'select' ? 'btn-primary' : '') + '" data-tool="select">Seç</button>' +
      '<button type="button" class="btn btn-sm ' + (activeTool === 'pen' ? 'btn-primary' : '') + '" data-tool="pen">Kalem</button>' +
      '<button type="button" class="btn btn-sm ' + (activeTool === 'text' ? 'btn-primary' : '') + '" data-tool="text">Metin</button>' +
      '<button type="button" class="btn btn-sm ' + (activeTool === 'measure' ? 'btn-primary' : '') + '" data-tool="measure">Ölçü</button>' +
      '<button type="button" class="btn btn-sm" data-tool="undo">Geri al (' + state.planDrawings.length + ')</button>' +
      '</div>' +
      '<div class="btn-row">' +
      '<input id="realPlanInput" type="file" accept="image/*" class="sr-only">' +
      '<label for="realPlanInput" class="btn btn-sm" role="button" tabindex="0">Kat planı yükle</label>' +
      (state.customPlanImage ? '<button type="button" class="btn btn-sm" data-action="reset-plan-img">Örnek plana dön</button>' : '') +
      '<button type="button" class="btn btn-sm" data-zoom="1" aria-pressed="' + (planZoom === 1) + '">100%</button>' +
      '<button type="button" class="btn btn-sm" data-zoom="1.35" aria-pressed="' + (planZoom === 1.35) + '">135%</button>' +
      '</div>' +
      '</div>' +
      (noticeMsg ? '<div class="banner banner-warn" style="margin-bottom:10px;"><span>' + noticeMsg + '</span></div>' : '') +
      '<div class="plan-canvas-wrap" style="overflow:auto;max-height:480px;">' + renderPlanSvg(state) + '</div>' +
      '<p class="muted" style="margin:8px 0 0;font-size:12.5px;">Kalem ile plan üzerinde serbest çizin; Metin ile nokta etiketi koyun; Ölçü ile iki nokta seçin (ölçek tanımsız olduğundan fiziksel metre hesaplanmaz).</p>' +
      '</div>' +
      '<div style="display:grid;gap:14px;min-width:0;">' +
      '<div class="card">' +
      '<div class="card-head"><h2>Fark Listesi (Erişilebilir Eşleşme)</h2><span class="badge badge-neutral">' + state.findings.length + ' nokta</span></div>' +
      '<div class="diff-list" role="listbox" aria-label="Plan fark listesi">' + listHtml + '</div>' +
      '</div>' +
      (selected
        ? '<div class="card">' +
          '<div class="card-head"><h3>Seçili Nokta: ' + selected.id + '</h3><span class="badge ' + (selected.confirmStatus === 'Teyit edildi' ? 'badge-ok' : 'badge-warn') + '">' + selected.confirmStatus + '</span></div>' +
          '<p style="margin:0 0 10px;"><strong>' + selected.title + '</strong><br><span class="muted">' + selected.room + '</span></p>' +
          '<p style="margin:0 0 12px;font-size:14px;">' + selected.rationale + '</p>' +
          '<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px;">' +
          '<div class="field"><label for="planDiffType">Fark türü</label>' +
          '<select id="planDiffType">' +
          '<option value="Eksik"' + (selected.diffType === 'Eksik' ? ' selected' : '') + '>Eksik</option>' +
          '<option value="Fazla"' + (selected.diffType === 'Fazla' ? ' selected' : '') + '>Fazla</option>' +
          '<option value="Değişim"' + (selected.diffType === 'Değişim' ? ' selected' : '') + '>Değişim</option>' +
          '</select></div>' +
          '<div class="field"><label for="planConfirmStatus">Teyit durumu</label>' +
          '<select id="planConfirmStatus">' +
          '<option value="Teyit gerek"' + (selected.confirmStatus === 'Teyit gerek' ? ' selected' : '') + '>Teyit gerek</option>' +
          '<option value="Teyit edildi"' + (selected.confirmStatus === 'Teyit edildi' ? ' selected' : '') + '>Teyit edildi</option>' +
          '</select></div>' +
          '</div>' +
          '<div class="btn-row">' +
          '<button type="button" class="btn btn-primary" data-action="save-diff">Farkı güncelle</button>' +
          '<button type="button" class="btn btn-dark" data-action="plan-to-rapor">Raporu aç</button>' +
          '</div>' +
          '</div>'
        : '') +
      '</div>' +
      '</div>';

    /* Bind toolbar */
    container.querySelectorAll('[data-tool]').forEach(btn => {
      btn.addEventListener('click', () => {
        const t = btn.dataset.tool;
        if (t === 'undo') {
          if (window.SahaModel.undoPlanDrawing()) announce('Son plan işareti geri alındı.');
          return;
        }
        activeTool = t;
        measureStart = null;
        noticeMsg = t === 'measure'
          ? 'Ölçü aracı: İki noktaya dokunun. Plan ölçeği tanımsız olduğu için fiziksel uzunluk hesaplanmaz.'
          : (t === 'text' ? 'Metin aracı: Etiket eklemek istediğiniz plan noktasına dokunun.' : '');
        render(container, window.SahaModel.getState(), announce);
      });
    });

    container.querySelectorAll('[data-zoom]').forEach(btn => {
      btn.addEventListener('click', () => {
        planZoom = Number(btn.dataset.zoom);
        render(container, window.SahaModel.getState(), announce);
      });
    });

    /* Bind pins & list */
    container.querySelectorAll('[data-diff-id], [data-pin-id]').forEach(el => {
      const pick = () => {
        const id = el.dataset.diffId || el.dataset.pinId;
        noticeMsg = '';
        window.SahaModel.selectFinding(id);
        announce('Plan noktası seçildi: ' + id);
      };
      el.addEventListener('click', pick);
      el.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); }
      });
    });

    /* Bind SVG drawing */
    const svg = container.querySelector('#planSvg');
    if (svg) {
      svg.addEventListener('pointerdown', e => {
        if (e.target.closest('.plan-pin')) return;
        const pt = svgPointPercent(svg, e);
        if (activeTool === 'pen') {
          drawingStroke = [pt];
          svg.setPointerCapture(e.pointerId);
        } else if (activeTool === 'text') {
          const txt = window.prompt('Plan etiketi (kısa metin):', 'Teyit noktası');
          if (txt && txt.trim()) {
            window.SahaModel.addPlanDrawing({ type: 'label', x: pt.x, y: pt.y, text: txt.trim().slice(0, 22) });
            announce('Plan metni eklendi.');
          }
        } else if (activeTool === 'measure') {
          if (!measureStart) {
            measureStart = pt;
            noticeMsg = 'İkinci noktayı seçin (ölçek tanımsız uyarısıyla çizilecek).';
            render(container, window.SahaModel.getState(), announce);
          } else {
            const start = measureStart;
            measureStart = null;
            noticeMsg = 'Ölçü çizgisi eklendi (ölçek tanımsız: fiziksel değer hesaplanmadı).';
            window.SahaModel.addPlanDrawing({ type: 'measure', x1: start.x, y1: start.y, x2: pt.x, y2: pt.y });
            announce('Ölçü çizgisi eklendi.');
          }
        }
      });

      svg.addEventListener('pointermove', e => {
        if (activeTool !== 'pen' || !drawingStroke) return;
        drawingStroke.push(svgPointPercent(svg, e));
      });

      svg.addEventListener('pointerup', () => {
        if (activeTool === 'pen' && drawingStroke && drawingStroke.length > 1) {
          window.SahaModel.addPlanDrawing({ type: 'pen', points: drawingStroke });
          announce('Kalem çizimi plana eklendi.');
        }
        drawingStroke = null;
      });
    }

    const saveDiffBtn = container.querySelector('[data-action="save-diff"]');
    if (saveDiffBtn && selected) {
      saveDiffBtn.addEventListener('click', () => {
        const diffType = container.querySelector('#planDiffType').value;
        const confirmStatus = container.querySelector('#planConfirmStatus').value;
        const res = window.SahaModel.updateFindingMeta(selected.id, { diffType, confirmStatus });
        if (res && res.blocked) {
          noticeMsg = res.reason;
          announce(res.reason);
          render(container, window.SahaModel.getState(), announce);
        } else {
          noticeMsg = selected.id + ' güncellendi: ' + diffType + ' / ' + confirmStatus + '.';
          announce(noticeMsg);
        }
      });
    }

    const planInput = container.querySelector('#realPlanInput');
    if (planInput) {
      planInput.addEventListener('change', () => {
        const file = planInput.files && planInput.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          noticeMsg = 'Gerçek kat planı yüklendi (' + file.name + '). Pin ve çizim araçları bu plan üzerinde çalışır.';
          window.SahaModel.setCustomPlanImage(reader.result, file.name);
          announce('Gerçek kat planı yüklendi.');
        };
        reader.readAsDataURL(file);
      });
    }

    const resetPlanBtn = container.querySelector('[data-action="reset-plan-img"]');
    if (resetPlanBtn) {
      resetPlanBtn.addEventListener('click', () => {
        noticeMsg = 'Örnek Ev kat planına dönüldü.';
        window.SahaModel.clearCustomPlanImage();
        announce('Örnek kat planına dönüldü.');
      });
    }

    const toRapor = container.querySelector('[data-action="plan-to-rapor"]');
    if (toRapor) toRapor.addEventListener('click', () => window.SahaModel.setView('rapor'));
  }

  return { render };
})();

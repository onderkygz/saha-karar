/* Saha Karar · Rapor Modülü (3 Dil, L2/L3, Gerçek Yerel İndirme ve Yazdırma) */
window.SahaRapor = (function () {
  function escHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function langMeta(lang) {
    if (lang === 'eksper') {
      return {
        label: 'Eksper Dili',
        leadTitle: '1. Kanıt, Yöntem ve Ölçüm Tablosu',
        leadIntro: 'Teknik inceleme kaydı: kanıtlar, yöntem etiketleri, K1 ölçüm paketi ve saha teyit durumu ayrıştırılarak sunulur.'
      };
    }
    if (lang === 'emlakci') {
      return {
        label: 'Emlakçı Dili',
        leadTitle: '1. Bekleyen Teyitler ve Paylaşılabilir Özet',
        leadIntro: 'Mülk paylaşımı ve randevu takibi için açık saha teyitleri ile eksik ölçüm başlıkları aşağıda özetlenmiştir.'
      };
    }
    return {
      label: 'Alıcı Dili',
      leadTitle: '1. Sonuç ve Sonraki Adım',
      leadIntro: 'Satın alma öncesi karar desteği için mevcut durum ve yapılması gereken bir sonraki adım sade biçimde özetlenmiştir.'
    };
  }

  function buildSectionsHtml(state) {
    const decision = window.SahaModel.computeDecision(state);
    const k1 = window.SahaModel.getK1Summary(state);
    const openConfs = window.SahaModel.getOpenConfirmations(state);
    const lang = state.reportLang || 'alici';
    const level = state.reportLevel || 'L2';
    const meta = langMeta(lang);

    const k1Block =
      '<div class="banner ' + decision.bannerClass + '">' +
      '<div><strong>' + escHtml(decision.headline) + '</strong>' +
      '<div style="font-size:13.5px;margin-top:4px;">' + escHtml(decision.detail) + '</div></div>' +
      '<span class="badge ' + decision.badgeClass + '">' + escHtml(decision.code) + '</span>' +
      '</div>';

    const findingsListHtml =
      '<table class="report-table">' +
      '<thead><tr><th>Kod</th><th>Bulgu ve Anlatım (' + escHtml(meta.label) + ')</th><th>Fark / Yöntem</th><th>Teyit</th></tr></thead>' +
      '<tbody>' +
      state.findings.map(f => {
        const line = (f.copy && f.copy[lang]) ? f.copy[lang] : f.rationale;
        return (
          '<tr>' +
          '<td class="mono"><strong>' + escHtml(f.id) + '</strong></td>' +
          '<td><strong>' + escHtml(f.title) + '</strong><div style="margin-top:3px;">' + escHtml(line) + '</div>' +
          (level === 'L3' ? '<div class="muted" style="font-size:12.5px;margin-top:4px;">Konum: ' + escHtml(f.room) + ' · Sonraki adım: ' + escHtml(f.nextStep) + '</div>' : '') +
          '</td>' +
          '<td>' + escHtml(f.diffType) + ' · ' + escHtml(f.methodTag) + '</td>' +
          '<td><span class="badge ' + (f.confirmStatus === 'Teyit edildi' ? 'badge-ok' : 'badge-warn') + '">' + escHtml(f.confirmStatus) + '</span></td>' +
          '</tr>'
        );
      }).join('') +
      '</tbody></table>';

    const measurementsHtml =
      '<table class="report-table">' +
      '<thead><tr><th>Ölçüm</th><th>Değer</th><th>Yöntem / Etiket</th><th>İlgili Bulgu</th></tr></thead>' +
      '<tbody>' +
      state.measurements.map(m =>
        '<tr><td>' + escHtml(m.label) + '</td><td class="mono"><strong>' + escHtml(m.value + ' ' + m.unit) + '</strong></td><td>' + escHtml(m.method) + '</td><td class="mono">' + escHtml(m.findingId) + '</td></tr>'
      ).join('') +
      '</tbody></table>';

    const k1TableHtml =
      '<table class="report-table">' +
      '<thead><tr><th>K1 Kalemi</th><th>Durum</th><th>Bağlı Bulgu</th></tr></thead>' +
      '<tbody>' +
      state.k1Checklist.map(item => {
        const done = state.k1Scenario === 'tam' ? true : item.done;
        return (
          '<tr><td>' + escHtml(item.label) + '</td>' +
          '<td><span class="badge ' + (done ? 'badge-ok' : 'badge-danger') + '">' + (done ? 'Tamamlandı' : 'Eksik') + '</span></td>' +
          '<td class="mono">' + escHtml(item.findingId) + '</td></tr>'
        );
      }).join('') +
      '</tbody></table>';

    const openConfHtml = openConfs.length
      ? '<ul style="margin:6px 0 0;padding-left:20px;">' +
        openConfs.map(f => '<li style="margin-bottom:6px;"><strong>' + escHtml(f.id) + ' (' + escHtml(f.title) + '):</strong> ' + escHtml((f.copy && f.copy[lang]) || f.nextStep) + '</li>').join('') +
        '</ul>'
      : '<p style="margin:6px 0 0;">Açık saha teyidi bulunmuyor.</p>';

    const l3ExtraHtml = level === 'L3'
      ? '<section><h3>Kanıt Listesi ve Sürüm Geçmişi (L3 Detay)</h3>' +
        (state.evidences.length
          ? '<table class="report-table"><thead><tr><th>Kanıt</th><th>Dosya Adı</th><th>Okunabilirlik</th><th>Son Sürüm</th></tr></thead><tbody>' +
            state.evidences.map(ev => {
              const latest = ev.versions && ev.versions[0] ? ev.versions[0].ver + ' · ' + ev.versions[0].note : ev.timestamp;
              return '<tr><td class="mono">' + escHtml(ev.id) + ' (' + escHtml(ev.findingId) + ')</td><td class="mono" style="word-break:break-all;font-size:12px;">' + escHtml(ev.filename) + '</td><td>' + (ev.readable ? 'Okunabilir' : 'Okunamıyor') + '</td><td>' + escHtml(latest) + '</td></tr>';
            }).join('') +
            '</tbody></table>'
          : '<p class="muted">Kayıtlı kanıt görseli yok.</p>') +
        '</section>'
      : '';

    /* Role-ordered sections: same numbers & decision, tailored first-section order */
    let orderedSections = '';
    if (lang === 'eksper') {
      orderedSections =
        '<section><h3>' + escHtml(meta.leadTitle) + '</h3><p class="muted" style="margin:4px 0 10px;">' + escHtml(meta.leadIntro) + '</p>' +
        measurementsHtml +
        '<div style="margin-top:12px;">' + k1TableHtml + '</div></section>' +
        '<section><h3>2. Bulgu ve Kanıt Özeti</h3>' + findingsListHtml + '</section>' +
        '<section><h3>3. Karar Özeti</h3>' + k1Block + '</section>' +
        l3ExtraHtml;
    } else if (lang === 'emlakci') {
      orderedSections =
        '<section><h3>' + escHtml(meta.leadTitle) + '</h3><p class="muted" style="margin:4px 0 10px;">' + escHtml(meta.leadIntro) + '</p>' +
        '<div class="stat-tile"><strong>Açık teyit sayısı:</strong> ' + openConfs.length + ' · <strong>K1 paketi:</strong> ' + k1.doneCount + '/' + k1.total + '</div>' +
        openConfHtml + '</section>' +
        '<section><h3>2. Karar ve K1 Ölçüm Durumu</h3>' + k1Block + '</section>' +
        '<section><h3>3. Özet Bulgu Tablosu</h3>' + findingsListHtml + '</section>' +
        '<section><h3>4. Ölçüm Kayıtları</h3>' + measurementsHtml + (level === 'L3' ? '<div style="margin-top:12px;">' + k1TableHtml + '</div>' : '') + '</section>' +
        l3ExtraHtml;
    } else {
      /* Alıcı */
      orderedSections =
        '<section><h3>' + escHtml(meta.leadTitle) + '</h3><p class="muted" style="margin:4px 0 10px;">' + escHtml(meta.leadIntro) + '</p>' +
        k1Block +
        '<div style="margin-top:10px;"><strong>Öncelikli sonraki adımlar (' + openConfs.length + ' açık teyit):</strong>' + openConfHtml + '</div></section>' +
        '<section><h3>2. Evdeki Bulgular</h3>' + findingsListHtml + '</section>' +
        '<section><h3>3. Ölçüm ve K1 Paketi</h3>' + measurementsHtml + (level === 'L3' ? '<div style="margin-top:12px;">' + k1TableHtml + '</div>' : '') + '</section>' +
        l3ExtraHtml;
    }

    return { orderedSections, decision, k1, openConfs, meta, lang, level };
  }

  function buildStandaloneReportHtml(state) {
    const built = buildSectionsHtml(state);
    return (
      '<!DOCTYPE html>\n<html lang="tr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n' +
      '<title>Saha Karar Raporu · ' + escHtml(state.project.name) + ' · ' + escHtml(built.meta.label) + ' (' + escHtml(built.level) + ')</title>\n' +
      '<style>' +
      'body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;color:#161D21;background:#FFFFFF;margin:0;padding:24px;line-height:1.5;}' +
      '.wrap{max-width:920px;margin:0 auto;display:grid;gap:18px;}' +
      '.head{border-bottom:2px solid #161D21;padding-bottom:12px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;}' +
      '.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;}' +
      '.muted{color:#475569;font-size:13.5px;}' +
      '.badge{display:inline-block;padding:3px 9px;border-radius:999px;font-size:12px;font-weight:700;border:1px solid #CBD5E1;}' +
      '.badge-danger{background:#FEF2F2;color:#991B1B;border-color:#FECACA;}' +
      '.badge-warn{background:#FFFBEB;color:#92400E;border-color:#FDE68A;}' +
      '.badge-ok{background:#F0FDF4;color:#166534;border-color:#BBF7D0;}' +
      '.banner{padding:12px 14px;border-radius:6px;border:1px solid #CBD5E1;display:flex;justify-content:space-between;gap:10px;align-items:center;flex-wrap:wrap;}' +
      '.banner-danger{background:#FEF2F2;color:#991B1B;border-color:#FECACA;}' +
      '.banner-warn{background:#FFFBEB;color:#92400E;border-color:#FDE68A;}' +
      '.banner-ok{background:#F0FDF4;color:#166534;border-color:#BBF7D0;}' +
      '.stat-tile{background:#F8FAFC;border:1px solid #D5DDE5;border-radius:6px;padding:10px 12px;}' +
      '.report-table{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:8px;}' +
      '.report-table th,.report-table td{text-align:left;padding:8px 10px;border-bottom:1px solid #D5DDE5;vertical-align:top;}' +
      '.report-table th{background:#F8FAFC;color:#475569;}' +
      '.disclaimer{border-top:1px solid #CBD5E1;padding-top:12px;font-size:12.5px;color:#475569;}' +
      '</style>\n</head>\n<body>\n<div class="wrap">\n' +
      '<header class="head"><div><h1 style="margin:0;font-size:20px;">' + escHtml(state.project.name) + ' · Elektrik Tesisatı Karar Destek Raporu</h1>' +
      '<div class="muted">' + escHtml(built.meta.label) + ' · ' + escHtml(built.level) + ' · Örnek veri kaydı</div></div>' +
      '<div class="mono" style="font-size:12.5px;">K1: ' + built.k1.doneCount + '/' + built.k1.total + ' · Açık Teyit: ' + built.openConfs.length + '</div></header>\n' +
      built.orderedSections +
      '\n<footer class="disclaimer"><strong>Yetki ve Kapsam Sınırı:</strong> Bu belge örnek veriyle üretilmiş yerel teknik karar desteği çıktısıdır. Resmi uygunluk belgesi, sertifika, hukuki bilirkişi raporu veya canlı çalışma yetkisi yerine geçmez.</footer>\n' +
      '</div>\n</body>\n</html>'
    );
  }

  function triggerLocalDownload(state, announce) {
    if (state.sim.downloadError) {
      announce('İndirme başarısız oldu. Önizleme ve taslak korundu; yeniden deneyebilir veya yazdırabilirsiniz.');
      return false;
    }
    try {
      const html = buildStandaloneReportHtml(state);
      const blob = new Blob([html], { type: 'text/html;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'saha-karar-ornek-ev-' + (state.reportLang || 'alici') + '-' + (state.reportLevel || 'L2').toLowerCase() + '.html';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 1500);
      announce('Rapor yerel HTML dosyası olarak indirildi (' + a.download + ').');
      return true;
    } catch (e) {
      announce('Yerel indirme başlatılamadı. Yazdır seçeneğini kullanabilirsiniz.');
      return false;
    }
  }

  function render(container, state, announce) {
    const built = buildSectionsHtml(state);

    container.innerHTML =
      '<div class="report-controls">' +
      '<div class="btn-row">' +
      '<div class="segmented" role="group" aria-label="Rapor dili">' +
      '<button type="button" data-rlang="alici" aria-pressed="' + (built.lang === 'alici') + '">Alıcı</button>' +
      '<button type="button" data-rlang="eksper" aria-pressed="' + (built.lang === 'eksper') + '">Eksper</button>' +
      '<button type="button" data-rlang="emlakci" aria-pressed="' + (built.lang === 'emlakci') + '">Emlakçı</button>' +
      '</div>' +
      '<div class="segmented" role="group" aria-label="Rapor seviyesi">' +
      '<button type="button" data-rlevel="L2" aria-pressed="' + (built.level === 'L2') + '">L2 Özet</button>' +
      '<button type="button" data-rlevel="L3" aria-pressed="' + (built.level === 'L3') + '">L3 Detay</button>' +
      '</div>' +
      '</div>' +
      '<div class="btn-row">' +
      '<button type="button" class="btn btn-primary" data-action="download-report">Yerel HTML indir</button>' +
      '<button type="button" class="btn btn-dark" data-action="print-report">Yazdır / PDF</button>' +
      '</div>' +
      '</div>' +

      (state.sim.downloadError
        ? '<div class="banner banner-danger" style="margin-bottom:14px;" role="alert">' +
          '<span><strong>İndirme başarısız (Simülasyon):</strong> Taslak ve önizleme korundu. Hata durumunu kapatıp yeniden deneyebilir veya yazdırabilirsiniz.</span>' +
          '<div class="btn-row">' +
          '<button type="button" class="btn btn-sm btn-primary" data-action="retry-download">Yeniden dene</button>' +
          '<button type="button" class="btn btn-sm" data-action="print-report">Yazdır</button>' +
          '</div></div>'
        : '') +

      '<article class="report-paper" aria-label="Rapor önizlemesi">' +
      '<header style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px;border-bottom:2px solid var(--graphite);padding-bottom:12px;">' +
      '<div>' +
      '<h1>' + escHtml(state.project.name) + ' · Teknik Karar Destek Raporu</h1>' +
      '<div class="muted">' + escHtml(built.meta.label) + ' · ' + escHtml(built.level) + ' · ' + escHtml(state.project.location) + '</div>' +
      '</div>' +
      '<div class="btn-row">' +
      '<span class="badge badge-neutral mono">K1: ' + built.k1.doneCount + '/' + built.k1.total + '</span>' +
      '<span class="badge ' + (built.openConfs.length ? 'badge-warn' : 'badge-ok') + ' mono">Açık Teyit: ' + built.openConfs.length + '</span>' +
      '<span class="badge ' + built.decision.badgeClass + '">' + escHtml(built.decision.code) + '</span>' +
      '</div>' +
      '</header>' +

      built.orderedSections +

      '<footer style="border-top:1px solid var(--border);padding-top:12px;font-size:13px;color:var(--muted);">' +
      '<strong>Yetki ve Kapsam Sınırı:</strong> Bu çıktı örnek veri ile üretilmiş yerel belgesel/teknik karar desteğidir. Resmi uygunluk belgesi, sertifika, hukuki bilirkişi raporu veya canlı çalışma yetkisi değildir.' +
      '</footer>' +
      '</article>';

    container.querySelectorAll('[data-rlang]').forEach(btn => {
      btn.addEventListener('click', () => {
        window.SahaModel.setReportLang(btn.dataset.rlang);
        announce('Rapor dili güncellendi: ' + langMeta(btn.dataset.rlang).label);
      });
    });

    container.querySelectorAll('[data-rlevel]').forEach(btn => {
      btn.addEventListener('click', () => {
        window.SahaModel.setReportLevel(btn.dataset.rlevel);
        announce('Rapor seviyesi güncellendi: ' + btn.dataset.rlevel);
      });
    });

    container.querySelectorAll('[data-action="download-report"]').forEach(btn => {
      btn.addEventListener('click', () => triggerLocalDownload(state, announce));
    });

    container.querySelectorAll('[data-action="retry-download"]').forEach(btn => {
      btn.addEventListener('click', () => {
        window.SahaModel.setSimFlag('downloadError', false);
        triggerLocalDownload(window.SahaModel.getState(), announce);
      });
    });

    container.querySelectorAll('[data-action="print-report"]').forEach(btn => {
      btn.addEventListener('click', () => {
        announce('Yazdırma penceresi açılıyor.');
        window.print();
      });
    });
  }

  return { render, buildStandaloneReportHtml, triggerLocalDownload };
})();

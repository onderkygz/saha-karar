/* Saha Karar · Tek Kaynak Yerel Veri Modeli (Örnek Ev) */
window.SahaModel = (function () {
  const STORAGE_KEY = 'saha_karar_ornek_ev_v1';

  function createInitialState() {
    return {
      activeView: 'projeler',
      selectedFindingId: 'F-01',
      selectedDiffId: 'F-01',
      selectedEvidenceId: 'EV-01',
      evidenceLayer: 'marked', // 'original' | 'marked'
      evidenceZoom: 1,
      reportLang: 'alici', // 'alici' | 'eksper' | 'emlakci'
      reportLevel: 'L2', // 'L2' | 'L3'
      k1Scenario: 'eksik', // 'eksik' | 'tam'
      sim: {
        offline: true,
        loading: false,
        storageError: false,
        downloadError: false
      },
      project: {
        id: 'PRJ-01',
        name: 'Örnek Ev',
        subtitle: 'Örnek Konut · Plan-Saha ve K1 İncelemesi (Örnek Veri)',
        lastActivity: '23 Aralık 2026, 14:05',
        location: 'Örnek Ev (Örnek veri, gerçek kullanıcı kaydı değildir)'
      },
      /* Yalnız K1 ölçüm paketi kalemleri: saha teyitlerinden kesin olarak ayrıdır */
      k1Checklist: [
        { id: 'K1-1', label: 'Topraklama ölçümü (21 Ω · Pratik/B)', done: true, findingId: 'F-03' },
        { id: 'K1-2', label: 'Yalıtım ölçümü', done: false, findingId: 'F-01' },
        { id: 'K1-3', label: 'Kaçak akım testi', done: false, findingId: 'F-02' },
        { id: 'K1-4', label: 'Yük tipi ölçüm kaydı', done: false, findingId: 'F-02' }
      ],
      findings: [
        {
          id: 'F-01',
          title: 'Priz grubu · Plan 4 / Saha 3',
          room: 'Mutfak · Kuzey Duvarı',
          severity: 'major', // 'kritik' | 'major' | 'minor'
          diffType: 'Eksik', // 'Eksik' | 'Fazla' | 'Değişim'
          confirmStatus: 'Teyit gerek', // 'Teyit gerek' | 'Teyit edildi'
          planCount: 4,
          fieldCount: 3,
          pin: { x: 68, y: 34 },
          methodTag: 'Teyit gerek',
          rationale: 'Planda dört priz noktası işaretli, sahada üç priz görüldü. Dördüncü noktanın konumu yerinde teyit edilmelidir.',
          nextStep: 'Dördüncü priz noktasını sahada kontrol et ve teyit kaydını güncelle.',
          copy: {
            alici: 'Planda dört priz var. Sahada üçü görüldü. Dördüncü nokta kontrol edilmeli.',
            eksper: 'Priz grubu · Plan 4 / Saha 3 · Teyit gerek.',
            emlakci: 'Priz sayısı farkı için saha teyidi bekleniyor.'
          },
          notes: ['Sahada üç priz sayıldı; dördüncü nokta için teyit bekleniyor.'],
          evidenceId: 'EV-01'
        },
        {
          id: 'F-02',
          title: 'RCD AC tipi · İnverter kanıtı yok',
          room: 'Hol · Daire Panosu',
          severity: 'major',
          diffType: 'Değişim',
          confirmStatus: 'Teyit gerek',
          planCount: null,
          fieldCount: null,
          pin: { x: 24, y: 26 },
          methodTag: 'Yük tipi doğrulanmadı',
          rationale: 'Panoda 0,03 A AC tipi RCD görülüyor. İnverter yük kanıtı bulunmadığı için yük tipi doğrulanmadı.',
          nextStep: 'Yük tipini doğrula ve ilgili K1 kaçak akım testi kaydını ekle.',
          copy: {
            alici: 'Panoda AC tipi RCD var. Yük tipi doğrulanmadığı için kontrol edilmesi gerekiyor.',
            eksper: 'RCD AC tipi (0,03 A) · Yük tipi doğrulanmadı · Teyit gerek.',
            emlakci: 'RCD yük tipi uyumu için saha teyidi bekleniyor.'
          },
          notes: ['RCD üzerinde AC tipi işareti okundu.'],
          evidenceId: 'EV-02'
        },
        {
          id: 'F-03',
          title: 'Topraklama · 21 Ω (Pratik/B)',
          room: 'Bina Girişi · Topraklama Noktası',
          severity: 'major',
          diffType: 'Değişim',
          confirmStatus: 'Teyit edildi',
          planCount: null,
          fieldCount: null,
          pin: { x: 24, y: 74 },
          methodTag: 'Pratik/B',
          rationale: 'Topraklama ölçümü 21 Ω olarak kayda geçti ve kendi yöntem etiketi olan Pratik/B ile işaretlendi.',
          nextStep: 'Topraklama iyileştirme gereksinimi için yetkili uzman incelemesi planla.',
          copy: {
            alici: 'Topraklama ölçümü 21 Ω (Pratik/B) olarak kaydedildi; uzman incelemesi önerilir.',
            eksper: 'Topraklama · 21 Ω · Pratik/B · Ölçüm kaydı mevcut.',
            emlakci: 'Topraklama ölçümü 21 Ω (Pratik/B) olarak kayıtlara işlendi.'
          },
          notes: ['Ölçüm kaydı Pratik/B yöntemiyle eklendi.'],
          evidenceId: 'EV-03'
        }
      ],
      evidences: [
        {
          id: 'EV-01',
          filename: 'ornek_ev_mutfak_pano_kuzey_duvar_priz_grubu_yuksek_cozunurluklu_kanit_20261223_v2.jpg',
          shortLabel: 'Mutfak Kuzey Duvarı (v2)',
          room: 'Mutfak',
          findingId: 'F-01',
          readable: true,
          timestamp: '23.12.2026 13:42',
          scene: 'kitchen_sockets',
          versions: [
            { ver: 'v2 (Güncel)', time: '13:42', note: 'Geniş açı, 3 priz görünür, 4. nokta belirsiz', readable: true },
            { ver: 'v1 (Önceki)', time: '13:35', note: 'İlk çekim, ışık yansıması vardı', readable: true }
          ]
        },
        {
          id: 'EV-02',
          filename: 'ornek_ev_daire_panosu_rcd_ac_tipi_detay_20261223.jpg',
          shortLabel: 'Daire Panosu · RCD AC',
          room: 'Hol / Pano',
          findingId: 'F-02',
          readable: true,
          timestamp: '23.12.2026 13:48',
          scene: 'panel_rcd',
          versions: [
            { ver: 'v1 (Güncel)', time: '13:48', note: 'AC tipi işareti ve 0,03 A etiketi net', readable: true }
          ]
        },
        {
          id: 'EV-03',
          filename: 'ornek_ev_topraklama_olcum_ekrani_21_ohm_20261223.jpg',
          shortLabel: 'Topraklama Ölçümü · 21 Ω',
          room: 'Bina Girişi',
          findingId: 'F-03',
          readable: true,
          timestamp: '23.12.2026 13:51',
          scene: 'earth_21ohm',
          versions: [
            { ver: 'v1 (Güncel)', time: '13:51', note: '21 Ω · Pratik/B ölçüm kaydı net okunuyor', readable: true }
          ]
        }
      ],
      measurements: [
        { id: 'M-01', label: 'Topraklama ölçümü', value: '21', unit: 'Ω', method: 'Pratik/B', findingId: 'F-03', time: '13:50' },
        { id: 'M-02', label: 'RCD anma akımı', value: '0,03', unit: 'A', method: 'AC tipi', findingId: 'F-02', time: '13:48' }
      ],
      voiceNotes: [
        { id: 'V-01', duration: '00:14', transcript: 'Mutfak kuzey duvarında üç priz görüldü, dördüncü nokta teyit bekliyor.', findingId: 'F-01', time: '13:43' }
      ],
      planDrawings: [
        { id: 'D-01', type: 'label', x: 68, y: 24, text: 'Plan 4 / Saha 3' }
      ],
      customPlanImage: null,
      pendingCapture: null,
      lastAiNotice: null,
      saveWarning: null
    };
  }

  let state = loadState();
  let captureSeq = 0;
  const listeners = new Set();
  const recentActionIds = new Map();

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && parsed.project && Array.isArray(parsed.findings)) {
          return Object.assign(createInitialState(), parsed);
        }
      }
    } catch (e) {}
    return createInitialState();
  }

  function persist() {
    if (state.sim.storageError) {
      state.saveWarning = 'Yerel kayıt başarısız oldu. Taslak bellekte korunuyor; yeniden deneyebilirsiniz.';
      return false;
    }
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      state.saveWarning = null;
      return true;
    } catch (e) {
      state.saveWarning = 'Tarayıcı depolamasına yazılamadı. Taslak bellekte korunuyor.';
      return false;
    }
  }

  function notify() {
    listeners.forEach(fn => fn(state));
  }

  function isDuplicateAction(actionKey) {
    const now = Date.now();
    const prev = recentActionIds.get(actionKey);
    if (prev && now - prev < 1200) return true;
    recentActionIds.set(actionKey, now);
    return false;
  }

  function getK1Summary(s) {
    const target = s || state;
    if (target.k1Scenario === 'tam') {
      return { complete: true, missing: [], doneCount: target.k1Checklist.length, total: target.k1Checklist.length };
    }
    const missing = target.k1Checklist.filter(item => !item.done);
    return {
      complete: missing.length === 0,
      missing,
      doneCount: target.k1Checklist.length - missing.length,
      total: target.k1Checklist.length
    };
  }

  function getOpenConfirmations(s) {
    const target = s || state;
    return target.findings.filter(f => f.confirmStatus !== 'Teyit edildi');
  }

  function computeDecision(s) {
    const target = s || state;
    const k1 = getK1Summary(target);
    const openConfs = getOpenConfirmations(target);
    const hasCritical = target.findings.some(f => f.severity === 'kritik');
    const hasUnreadable = target.evidences.some(ev => !ev.readable);

    /* Eksik K1 durumunda yalnız "VERİ YETERSİZ · K1 ölçüm şart" ve eksikler gösterilir */
    if (!k1.complete) {
      const missingLabels = k1.missing.map(m => m.label).join(', ');
      return {
        code: 'VERİ YETERSİZ',
        badgeClass: 'badge-danger',
        bannerClass: 'banner-danger',
        headline: 'VERİ YETERSİZ · K1 ölçüm şart',
        detail: 'Eksik K1 kalemleri (' + k1.missing.length + '): ' + missingLabels + '.'
      };
    }

    if (hasCritical) {
      return {
        code: 'KRİTİK BULGU',
        badgeClass: 'badge-danger',
        bannerClass: 'banner-danger',
        headline: 'KRİTİK BULGU · İnceleme ve revizyon gerekli',
        detail: 'K1 ölçüm paketi tam ancak kritik bulgu mevcut.'
      };
    }

    if (openConfs.length > 0) {
      return {
        code: 'TEYİT BEKLİYOR',
        badgeClass: 'badge-warn',
        bannerClass: 'banner-warn',
        headline: 'K1 paketi tam · ' + openConfs.length + ' açık teyit var',
        detail: 'K1 ölçüm paketi tamamlandı ancak plan-saha teyitleri bağımsız olarak açık kalır.'
      };
    }

    if (hasUnreadable) {
      return {
        code: 'KANIT YENİLE',
        badgeClass: 'badge-warn',
        bannerClass: 'banner-warn',
        headline: 'Okunamayan kanıt var · Tekrar çekim gerekli',
        detail: 'K1 ve teyitler kapalı ancak okunamayan kanıt görseli yenilenmelidir.'
      };
    }

    return {
      code: 'TAMAMLANDI',
      badgeClass: 'badge-ok',
      bannerClass: 'banner-ok',
      headline: 'K1 tam ve açık teyit yok (Örnek karar desteği)',
      detail: 'Tüm örnek adımlar kapatıldı. Bu çıktı sertifika veya resmi uygunluk belgesi değildir.'
    };
  }

  return {
    getState() { return state; },
    subscribe(fn) { listeners.add(fn); return () => listeners.delete(fn); },
    getK1Summary,
    getOpenConfirmations,
    computeDecision,

    setView(viewId) {
      state.activeView = viewId;
      persist();
      notify();
    },

    selectFinding(id) {
      state.selectedFindingId = id;
      state.selectedDiffId = id;
      const f = state.findings.find(x => x.id === id);
      if (f && f.evidenceId && state.evidences.some(e => e.id === f.evidenceId)) {
        state.selectedEvidenceId = f.evidenceId;
      }
      persist();
      notify();
    },

    selectEvidence(id) {
      state.selectedEvidenceId = id;
      persist();
      notify();
    },

    setEvidenceLayer(layer) {
      state.evidenceLayer = layer === 'original' ? 'original' : 'marked';
      persist();
      notify();
    },

    setEvidenceZoom(zoom) {
      state.evidenceZoom = Math.max(1, Math.min(2, Number(zoom) || 1));
      persist();
      notify();
    },

    toggleK1Scenario() {
      state.k1Scenario = state.k1Scenario === 'eksik' ? 'tam' : 'eksik';
      persist();
      notify();
    },

    toggleK1Item(id) {
      if (state.k1Scenario === 'tam') state.k1Scenario = 'eksik';
      const item = state.k1Checklist.find(x => x.id === id);
      if (item) item.done = !item.done;
      persist();
      notify();
    },

    updateFindingMeta(id, patch) {
      const f = state.findings.find(x => x.id === id);
      if (!f) return { blocked: false };
      if (patch.confirmStatus === 'Teyit edildi') {
        const ev = state.evidences.find(e => e.id === f.evidenceId);
        if (ev && !ev.readable) {
          return { blocked: true, reason: 'Bağlı kanıt görseli okunamıyor. Önce ilgili bulgu için kanıtı tekrar çekin.' };
        }
      }
      Object.assign(f, patch);
      state.project.lastActivity = 'Az önce güncellendi';
      persist();
      notify();
      return { blocked: false };
    },

    addNoteToFinding(id, text) {
      const clean = (text || '').trim();
      if (!clean) return false;
      if (isDuplicateAction('note:' + id + ':' + clean)) return false;
      const f = state.findings.find(x => x.id === id);
      if (!f) return false;
      f.notes.unshift(clean);
      state.project.lastActivity = 'Az önce not eklendi';
      persist();
      notify();
      return true;
    },

    addFinding(payload) {
      const title = (payload.title || '').trim();
      const rationale = (payload.rationale || '').trim();
      if (!title || !rationale) return null;
      if (isDuplicateAction('finding:' + title + ':' + rationale)) return null;
      const nextNum = state.findings.length + 1;
      const id = 'F-0' + nextNum;
      const newFinding = {
        id,
        title,
        room: (payload.room || 'Mutfak / Genel').trim(),
        severity: payload.severity || 'major',
        diffType: payload.diffType || 'Eksik',
        confirmStatus: 'Teyit gerek',
        planCount: null,
        fieldCount: null,
        pin: { x: 48 + ((nextNum * 7) % 28), y: 42 + ((nextNum * 9) % 24) },
        methodTag: 'Teyit gerek',
        rationale,
        nextStep: (payload.nextStep || 'Yerinde kontrol edilmelidir.').trim(),
        copy: {
          alici: title + '. ' + rationale,
          eksper: title + ' · ' + (payload.diffType || 'Eksik') + ' · Teyit gerek.',
          emlakci: title + ' için saha teyidi bekleniyor.'
        },
        notes: [],
        evidenceId: state.selectedEvidenceId || null
      };
      state.findings.unshift(newFinding);
      state.selectedFindingId = id;
      state.selectedDiffId = id;
      state.project.lastActivity = 'Az önce yeni bulgu eklendi';
      persist();
      notify();
      return newFinding;
    },

    stageCapture(kind, targetFindingId) {
      const unreadable = kind === 'unreadable';
      const fId = targetFindingId || state.selectedFindingId || 'F-01';
      const f = state.findings.find(x => x.id === fId);
      const cleanScene = fId === 'F-02' ? 'panel_rcd' : (fId === 'F-03' ? 'earth_21ohm' : 'kitchen_sockets');
      captureSeq += 1;
      state.pendingCapture = {
        id: 'CAP-' + Date.now() + '-' + captureSeq,
        readable: !unreadable,
        scene: unreadable ? 'unreadable_blur' : cleanScene,
        dataUrl: null,
        sha256: null,
        filename: unreadable
          ? 'ornek_ev_' + fId.toLowerCase() + '_okunamayan_cekim_' + Date.now() + '.jpg'
          : 'ornek_ev_' + fId.toLowerCase() + '_yenilenen_kanit_' + Date.now() + '.jpg',
        shortLabel: (f ? f.id + ' · ' : '') + (unreadable ? 'Okunamayan Çekim' : 'Yenilenen Kanıt'),
        findingId: fId
      };
      notify();
    },

    stageUploadedCapture(payload) {
      const fId = payload.findingId || state.selectedFindingId || 'F-01';
      const f = state.findings.find(x => x.id === fId);
      captureSeq += 1;
      state.pendingCapture = {
        id: 'CAP-' + Date.now() + '-' + captureSeq,
        readable: true,
        scene: 'uploaded_photo',
        dataUrl: payload.dataUrl,
        sha256: payload.sha256 || null,
        filename: payload.filename || ('saha_foto_' + Date.now() + '.jpg'),
        shortLabel: (f ? f.id + ' · ' : '') + 'Gerçek Saha Fotoğrafı',
        findingId: fId
      };
      state.lastAiNotice = null;
      notify();
    },

    setLastAiNotice(notice) {
      state.lastAiNotice = notice;
      notify();
    },

    setCustomPlanImage(dataUrl, filename) {
      state.customPlanImage = { dataUrl, filename: filename || 'yuklenen_kat_plani.png' };
      state.project.lastActivity = 'Az önce kat planı yüklendi';
      persist();
      notify();
    },

    clearCustomPlanImage() {
      state.customPlanImage = null;
      persist();
      notify();
    },

    discardCapture() {
      state.pendingCapture = null;
      notify();
    },

    savePendingCapture() {
      if (!state.pendingCapture) return null;
      const cap = state.pendingCapture;
      if (isDuplicateAction('cap:' + cap.id)) return null;

      const finding = state.findings.find(x => x.id === cap.findingId);
      const existingEv = finding && finding.evidenceId
        ? state.evidences.find(e => e.id === finding.evidenceId)
        : null;

      if (existingEv) {
        /* Görüntü yenilenince eski kanıtın izini versions[] içinde koru ve güncel kanıtı güncelle */
        const nextVerNum = existingEv.versions.length + 1;
        existingEv.versions = existingEv.versions.map(v => ({
          ver: v.ver.replace(' (Güncel)', ' (Önceki)'),
          time: v.time,
          note: v.note,
          readable: v.readable
        }));
        existingEv.versions.unshift({
          ver: 'v' + nextVerNum + ' (Güncel)',
          time: 'Az önce',
          note: cap.dataUrl
            ? 'Gerçek fotoğraf yüklendi' + (cap.sha256 ? ' · SHA-256: ' + cap.sha256.slice(0, 12) : '')
            : (cap.readable ? 'Yenilenen net çekim' : 'Okunamayan çekim; teyidi kapatmaz'),
          readable: cap.readable
        });
        existingEv.filename = cap.filename;
        existingEv.shortLabel = cap.shortLabel + ' (v' + nextVerNum + ')';
        existingEv.readable = cap.readable;
        existingEv.scene = cap.scene;
        existingEv.dataUrl = cap.dataUrl || null;
        existingEv.sha256 = cap.sha256 || null;
        existingEv.timestamp = 'Az önce';
        state.selectedEvidenceId = existingEv.id;
        state.pendingCapture = null;
        state.project.lastActivity = 'Az önce kanıt yenilendi (' + existingEv.id + ')';
        persist();
        notify();
        return existingEv;
      }

      const newId = 'EV-0' + (state.evidences.length + 1);
      const ev = {
        id: newId,
        filename: cap.filename,
        shortLabel: cap.shortLabel,
        room: finding ? finding.room : 'Saha Çekimi',
        findingId: cap.findingId,
        readable: cap.readable,
        timestamp: 'Az önce',
        scene: cap.scene,
        dataUrl: cap.dataUrl || null,
        sha256: cap.sha256 || null,
        versions: [{
          ver: 'v1 (Güncel)',
          time: 'Az önce',
          note: cap.dataUrl
            ? 'Gerçek fotoğraf yüklendi' + (cap.sha256 ? ' · SHA-256: ' + cap.sha256.slice(0, 12) : '')
            : (cap.readable ? 'Net saha çekimi' : 'Okunamıyor; tekrar çekim gerekli'),
          readable: cap.readable
        }]
      };
      state.evidences.unshift(ev);
      if (finding) finding.evidenceId = newId;
      state.selectedEvidenceId = newId;
      state.pendingCapture = null;
      state.project.lastActivity = 'Az önce kanıt eklendi';
      persist();
      notify();
      return ev;
    },

    addMeasurement(label, value, unit, method) {
      const cleanVal = (value || '').trim();
      const cleanLabel = (label || '').trim();
      if (!cleanLabel || !cleanVal) return null;
      if (isDuplicateAction('meas:' + cleanLabel + ':' + cleanVal)) return null;
      const item = {
        id: 'M-0' + (state.measurements.length + 1),
        label: cleanLabel,
        value: cleanVal,
        unit: unit || 'Ω',
        method: method || 'Saha ölçümü',
        findingId: state.selectedFindingId || 'F-01',
        time: 'Az önce'
      };
      state.measurements.unshift(item);
      state.project.lastActivity = 'Az önce ölçüm kaydedildi';
      persist();
      notify();
      return item;
    },

    addVoiceNote(transcript) {
      const clean = (transcript || '').trim();
      if (!clean) return null;
      if (isDuplicateAction('voice:' + clean)) return null;
      const item = {
        id: 'V-0' + (state.voiceNotes.length + 1),
        duration: '00:09',
        transcript: clean,
        findingId: state.selectedFindingId || 'F-01',
        time: 'Az önce'
      };
      state.voiceNotes.unshift(item);
      persist();
      notify();
      return item;
    },

    addPlanDrawing(drawing) {
      state.planDrawings.push(Object.assign({ id: 'D-' + Date.now() }, drawing));
      persist();
      notify();
    },

    undoPlanDrawing() {
      if (!state.planDrawings.length) return false;
      state.planDrawings.pop();
      persist();
      notify();
      return true;
    },

    setReportLang(lang) {
      state.reportLang = lang;
      persist();
      notify();
    },

    setReportLevel(level) {
      state.reportLevel = level;
      persist();
      notify();
    },

    setSimFlag(key, val) {
      state.sim[key] = Boolean(val);
      if (key === 'storageError' && !val) persist();
      notify();
    },

    clearEvidencesForEmptyTest() {
      state.evidences = [];
      state.selectedEvidenceId = null;
      persist();
      notify();
    },

    retryPersist() {
      state.sim.storageError = false;
      const ok = persist();
      notify();
      return ok;
    },

    resetAll() {
      try { localStorage.removeItem(STORAGE_KEY); } catch (e) {}
      state = createInitialState();
      persist();
      notify();
    }
  };
})();

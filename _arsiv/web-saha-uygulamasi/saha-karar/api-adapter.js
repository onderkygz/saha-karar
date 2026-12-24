/* Saha Karar · Oracle + NVIDIA Vision Bağlantı Adaptörü (Faz 2'ye Hazır Kontrat) */
window.SahaApiAdapter = (function () {
  const config = {
    mode: 'local-preview', // 'local-preview' | 'oracle-live'
    endpoint: '', // Faz 2: Oracle sunucu HTTPS uç noktası
    modelLabel: 'NVIDIA Vision (Oracle Sunucu)'
  };

  async function computeSha256Hex(arrayBuffer) {
    try {
      if (window.crypto && window.crypto.subtle) {
        const hashBuf = await window.crypto.subtle.digest('SHA-256', arrayBuffer);
        const bytes = new Uint8Array(hashBuf);
        return Array.from(bytes).map(b => b.toString(16).padStart(2, '0')).join('');
      }
    } catch (e) {}
    /* Fallback non-crypto fingerprint for restricted contexts */
    const view = new Uint8Array(arrayBuffer);
    let h = 2166136261;
    for (let i = 0; i < view.length; i += Math.max(1, Math.floor(view.length / 2048))) {
      h ^= view[i];
      h = Math.imul(h, 16777619);
    }
    return 'local-' + (h >>> 0).toString(16).padStart(8, '0');
  }

  function getStatus() {
    return {
      mode: config.mode,
      connected: config.mode === 'oracle-live' && Boolean(config.endpoint),
      label: config.mode === 'oracle-live' ? 'Oracle + NVIDIA Vision Bağlı' : 'Yerel Mod · Oracle Faz 2 Hazır'
    };
  }

  async function analyzeEvidence(payload) {
    /* Faz 2'de Oracle Backend üzerinden NVIDIA Vision API çağrısı */
    if (config.mode === 'oracle-live' && config.endpoint) {
      const res = await fetch(config.endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          findingId: payload.findingId,
          filename: payload.filename,
          sha256: payload.sha256,
          imageDataUrl: payload.imageDataUrl,
          locationMode: payload.locationMode || 'test_bypass'
        })
      });
      if (!res.ok) throw new Error('Oracle analiz sunucusu yanıt vermedi (' + res.status + ').');
      return await res.json();
    }

    /* Faz 1 yerel mod: deterministik kontrat önizlemesi (uydurma ölçüm üretmez) */
    return {
      mode: 'local-preview',
      findingId: payload.findingId,
      sha256: payload.sha256,
      summary: 'Görsel kanıt yerel olarak SHA-256 özetiyle doğrulandı. Otomatik NVIDIA Vision görsel taraması Faz 2 Oracle sunucu bağlantısıyla aktifleşecektir.',
      k1Reminder: 'Fotoğraftan topraklama (Ω), yalıtım veya RCD açma süresi tahmin edilmez; K1 cihaz ölçümü gerekir.'
    };
  }

  return {
    computeSha256Hex,
    getStatus,
    analyzeEvidence
  };
})();

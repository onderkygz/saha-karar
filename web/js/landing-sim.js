/**
 * Veltor — Interactive Eye & Referee Simulator + Navigation + Reduced-Motion Reveal
 * Deterministic demo rules strictly mirroring KARAR-1..6 invariants.
 */

(function () {
  'use strict';

  // Mobile menu toggle
  const header = document.querySelector('.v-header');
  const menuBtn = document.getElementById('veltorMenuToggle');
  if (header && menuBtn) {
    menuBtn.addEventListener('click', () => {
      const open = header.classList.toggle('is-open');
      menuBtn.setAttribute('aria-expanded', String(open));
    });
  }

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
      { threshold: 0.12 }
    );
    reveals.forEach((el) => io.observe(el));
  }

  // Deterministic "Eye & Referee" Simulator (Hero)
  const simDisplay = document.getElementById('simDisplay');
  if (!simDisplay) return;

  const simDecision = document.getElementById('simDecision');
  const simScore = document.getElementById('simScore');
  const simReason = document.getElementById('simReason');
  const simBar = document.getElementById('simBar');
  const k1Check = document.getElementById('simK1');
  const rcdCheck = document.getElementById('simRcd');
  const burnCheck = document.getElementById('simBurn');
  const emergCheck = document.getElementById('simEmergency');
  const gridButtons = document.querySelectorAll('[data-sim-grid]');

  let gridType = 'TT';

  function evaluate() {
    const hasK1 = Boolean(k1Check && k1Check.checked);
    const hasRcd = Boolean(rcdCheck && rcdCheck.checked);
    const hasBurn = Boolean(burnCheck && burnCheck.checked);
    const isEmergency = Boolean(emergCheck && emergCheck.checked);

    let code = 'KARAR-1 · GÜVENLİ';
    let score = 92;
    let reason = `${gridType} topolojisinde K1 ölçümü ve 30 mA RCD doğrulaması mevcut; kritik görsel kusur yok.`;

    if (isEmergency) {
      code = 'KARAR-5 · ACİL ENERJİ KESME';
      score = 0;
      reason = 'Aktif çarpılma, yanık kokusu, kıvılcım veya ıslak hacimde açık 230V tespit edildi. Analiz durdurulur; ödeme duvarından muaftır.';
    } else if (hasBurn) {
      code = 'KARAR-3 · RİSKLİ';
      score = 28;
      reason = 'Pano içi termal iz veya yanık belirtisi yüksek risk oluşturur. Can ve mal güvenliği için müdahale öncesi kullanım durdurulmalıdır.';
    } else if (!hasK1) {
      code = 'KARAR-4 · VERİ YETERSİZ';
      score = 54;
      reason = `${gridType} için K1 cihaz ölçümü eksik (${gridType === 'TN' ? 'Zs' : gridType === 'IT' ? 'IMD' : 'topraklama Ohm'} / Meger / RCD). K1 olmadan asla KARAR-1 üretilmez.`;
    } else if (!hasRcd) {
      code = 'KARAR-2 · REVİZYON ŞART';
      score = 62;
      reason = 'K1 ölçümü mevcut ancak 30 mA kaçak akım koruma şalteri (RCD) doğrulanamadı. Revizyon ve yeniden test gerekir.';
    } else {
      score = gridType === 'TT' ? 92 : gridType === 'TN' ? 90 : 88;
    }

    simDisplay.classList.toggle('is-emergency', isEmergency);
    if (simDecision) simDecision.textContent = code;
    if (simScore) simScore.textContent = `${score} / 100`;
    if (simReason) simReason.textContent = reason;
    if (simBar) simBar.style.transform = `scaleX(${Math.max(0.03, score / 100)})`;
  }

  gridButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      gridType = btn.dataset.simGrid || 'TT';
      gridButtons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      evaluate();
    });
  });

  [k1Check, rcdCheck, burnCheck, emergCheck].forEach((input) => {
    if (input) input.addEventListener('change', evaluate);
  });

  evaluate();
})();

/**
 * Panel Modülü (F2)
 * Oturum geçmişi, yeni ekspertiz, rapor erişimi.
 */

import { api, tokenManager } from './api.js';
import { requireAuth } from './auth.js';

/**
 * Paneli başlat
 */
export function initDashboard() {
  if (!requireAuth()) return;

  initRoleNav();
  loadSessionHistory();
  initNewInspectionWizard();
}

/**
 * F-A2: Rol, belge ve abonelik bazlı navigasyon görünürlüğü.
 * Hakem Kuyruğu yalnız onaylı eksper/admin; Admin yalnız admin;
 * subscription expired ise Yeni Ekspertiz kilitli + Paket Yükselt görünür.
 */
async function initRoleNav() {
  try {
    const { ok, data: me } = await api.me();
    if (!ok || !me) return;
    const role = me.role;
    const docStatus = me.document_status;
    const subStatus = me.subscription_status;

    const review = document.getElementById('actionReview');
    const admin = document.getElementById('actionAdmin');
    const upgrade = document.getElementById('actionUpgrade');
    const emergency = document.getElementById('actionEmergency');
    const newInsp = document.getElementById('actionNewInspection');
    const notice = document.getElementById('expiredNotice');

    // Hakem Kuyruğu: onaylı eksper veya admin
    if (review) {
      const showReview = (role === 'eksper' && docStatus === 'approved') || role === 'admin';
      review.classList.toggle('hidden', !showReview);
    }
    // Admin Panel: yalnız admin
    if (admin) {
      admin.classList.toggle('hidden', role !== 'admin');
    }
    // Abonelik expired: Yeni Ekspertiz kilitli, Paket Yükselt + KARAR-5 acil güvenlik görünür
    if (subStatus === 'expired') {
      if (newInsp) {
        newInsp.classList.add('locked');
        newInsp.setAttribute('aria-disabled', 'true');
        newInsp.addEventListener('click', (e) => { e.preventDefault(); }, { capture: true });
      }
      if (upgrade) upgrade.classList.remove('hidden');
      if (emergency) emergency.classList.remove('hidden');
      if (notice) notice.classList.remove('hidden');
    }
  } catch (e) {
    // Rol alınamazsa varsayılan: yalnız temel kartlar görünür (güvenli tarafta kal)
  }
}

/**
 * Oturum geçmişini yükle
 */
async function loadSessionHistory() {
  const container = document.getElementById('sessionHistory');
  if (!container) return;

  container.innerHTML = '<p class="loading">Oturum geçmişi yükleniyor...</p>';
  try {
    const { ok, data } = await api.listSessions();
    if (!ok) {
      throw new Error(data?.detail || 'Oturum listesi alınamadı');
    }
    const sessions = Array.isArray(data?.sessions) ? data.sessions : [];
    if (sessions.length === 0) {
      container.innerHTML = `
        <div class="empty-state">
          <p>Henüz ekspertiz oturumu yok.</p>
          <button id="startNewInspection" class="btn btn-primary">Yeni Ekspertiz Başlat</button>
        </div>
      `;
      document.getElementById('startNewInspection')?.addEventListener('click', () => {
        window.location.href = '/new-inspection.html';
      });
      return;
    }

    const cards = sessions.map((s) => {
      const decision = s.decision_code ? `${s.decision_code}${s.score != null ? ` · ${s.score}/100` : ''}` : 'Ölçüm bekleniyor';
      const addr = (s.address || 'Adres belirtilmedi').replace(/[<>]/g, '');
      const dateStr = s.created_at ? new Date(s.created_at).toLocaleDateString('tr-TR') : '';
      return `
        <div class="document-card">
          <div>
            <strong>${addr}</strong>
            <div class="meta">${s.session_id} · ${dateStr} · ${s.facility_class || 'konut'}</div>
          </div>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <span class="status-pill">${decision}</span>
            <a class="btn btn-outline btn-sm" href="/report.html?session=${encodeURIComponent(s.session_id)}">Rapor</a>
          </div>
        </div>
      `;
    }).join('');
    container.innerHTML = `<div class="documents-list">${cards}</div>`;
  } catch (error) {
    container.innerHTML = `
      <div class="error-state">
        <p>Oturum geçmişi yüklenemedi: ${error.message}</p>
        <button id="retrySessionsBtn" class="btn btn-outline btn-sm">Tekrar Dene</button>
      </div>
    `;
    document.getElementById('retrySessionsBtn')?.addEventListener('click', loadSessionHistory);
  }
}

/**
 * Yeni ekspertiz sihirbazını başlat
 */
function initNewInspectionWizard() {
  const wizard = document.getElementById('inspectionWizard');
  if (!wizard) return;

  let currentStep = 1;

  function showStep(step) {
    wizard.querySelectorAll('.wizard-step').forEach(el => {
      el.classList.toggle('active', parseInt(el.dataset.step) === step);
    });
    currentStep = step;
  }

  // Adım 1: Adres ve temel bilgiler
  const form1 = document.getElementById('wizardStep1');
  form1?.addEventListener('submit', (e) => {
    e.preventDefault();
    showStep(2);
  });

  // Adım 2: Fotoğraf çekme
  const form2 = document.getElementById('wizardStep2');
  form2?.addEventListener('submit', async (e) => {
    e.preventDefault();
    showStep(3);
  });

  // Adım 3: K1 ölçümleri
  const form3 = document.getElementById('wizardStep3');
  form3?.addEventListener('submit', async (e) => {
    e.preventDefault();
    showStep(4);
  });

  // Adım 4: Rapor
  showStep(1);
}

/**
 * Rapor görüntüleme
 */
export async function viewReport(sessionId) {
  const container = document.getElementById('reportContainer');
  if (!container) return;

  try {
    container.innerHTML = '<p class="loading">Rapor yükleniyor...</p>';

    const report = await api.getReport(sessionId, 'L2', 'alici', false);

    if (report.report_markdown) {
      container.innerHTML = `
        <div class="report-content">
          <pre>${report.report_markdown}</pre>
          <button id="downloadReport" class="btn">PDF İndir</button>
        </div>
      `;

      document.getElementById('downloadReport')?.addEventListener('click', () => {
        window.open(`/api/v1/report/download/${report.report_number}`, '_blank');
      });
    } else {
      container.innerHTML = '<p class="error-state">Rapor bulunamadı.</p>';
    }
  } catch (error) {
    container.innerHTML = `<p class="error-state">Rapor yüklenemedi: ${error.message}</p>`;
  }
}

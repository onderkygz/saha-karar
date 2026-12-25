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

  loadSessionHistory();
  initNewInspectionWizard();
}

/**
 * Oturum geçmişini yükle
 */
async function loadSessionHistory() {
  const container = document.getElementById('sessionHistory');
  if (!container) return;

  // Şimdilik örnek veri (API entegrasyonu sonra)
  container.innerHTML = `
    <div class="empty-state">
      <p>Henüz ekspertiz oturumu yok.</p>
      <button id="startNewInspection" class="btn btn-primary">Yeni Ekspertiz Başlat</button>
    </div>
  `;

  document.getElementById('startNewInspection')?.addEventListener('click', () => {
    window.location.href = '/new-inspection.html';
  });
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

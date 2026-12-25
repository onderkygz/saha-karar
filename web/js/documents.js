/**
 * Mesleki Belge Modülü (F2)
 * Belge yükleme, durum takibi, admin onay kuyruğu.
 */

import { api, tokenManager } from './api.js';

/**
 * Belge yükleme formunu başlat
 */
export function initDocumentUpload() {
  const form = document.getElementById('documentUploadForm');
  if (!form) return;

  const fileInput = document.getElementById('documentFile');
  const preview = document.getElementById('documentPreview');
  const submitBtn = document.getElementById('documentSubmitBtn');

  // Dosya seçildiğinde önizleme
  fileInput?.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Format kontrolü
    const allowedTypes = ['image/jpeg', 'image/png', 'application/pdf'];
    if (!allowedTypes.includes(file.type)) {
      showDocError('Desteklenmeyen dosya formatı. JPEG, PNG veya PDF yükleyin.');
      fileInput.value = '';
      return;
    }

    // Boyut kontrolü (10 MB)
    if (file.size > 10 * 1024 * 1024) {
      showDocError('Dosya boyutu 10 MB\'ı geçemez.');
      fileInput.value = '';
      return;
    }

    // Önizleme
    if (file.type.startsWith('image/')) {
      const reader = new FileReader();
      reader.onload = (e) => {
        preview.innerHTML = `<img src="${e.target.result}" alt="Belge önizleme" style="max-width: 300px;">`;
      };
      reader.readAsDataURL(file);
    } else {
      preview.innerHTML = `<p>PDF dosyası: ${file.name}</p>`;
    }
  });

  // Form gönderimi
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const file = fileInput?.files[0];
    const documentType = document.getElementById('documentType')?.value;

    if (!file || !documentType) {
      showDocError('Lütfen dosya ve belge türü seçin.');
      return;
    }

    try {
      submitBtn.disabled = true;
      submitBtn.textContent = 'Yükleniyor...';

      const result = await api.uploadDocument(file, documentType);

      if (result.document_id) {
        showDocSuccess('Belge yüklendi. Admin onayı bekleniyor.');
        form.reset();
        preview.innerHTML = '';
        loadMyDocuments();
      } else {
        showDocError(result.detail || 'Yükleme başarısız.');
      }
    } catch (error) {
      showDocError('Hata: ' + error.message);
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = 'Yükle';
    }
  });
}

/**
 * Kullanıcının belgelerini yükle
 */
export async function loadMyDocuments() {
  const container = document.getElementById('myDocuments');
  if (!container) return;

  try {
    const documents = await api.getMyDocuments();

    if (!documents.length) {
      container.innerHTML = '<p class="empty-state">Henüz belge yüklenmedi.</p>';
      return;
    }

    container.innerHTML = documents.map(doc => `
      <div class="document-card" data-id="${doc.id}">
        <div class="document-header">
          <span class="document-type">${doc.document_type}</span>
          <span class="document-status status-${doc.status}">${formatStatus(doc.status)}</span>
        </div>
        <div class="document-meta">
          <small>Yüklenme: ${new Date(doc.created_at).toLocaleDateString('tr-TR')}</small>
          ${doc.rejection_reason ? `<small class="rejection">Red gerekçesi: ${doc.rejection_reason}</small>` : ''}
        </div>
        ${doc.status === 'reddedildi' ? `
          <button class="btn-reupload" data-id="${doc.id}">Yeniden Yükle</button>
        ` : ''}
      </div>
    `).join('');
  } catch (error) {
    container.innerHTML = `<p class="error-state">Belgeler yüklenemedi: ${error.message}</p>`;
  }
}

/**
 * Admin belge onay kuyruğunu yükle
 */
export async function loadAdminDocumentQueue() {
  const container = document.getElementById('adminDocumentQueue');
  if (!container) return;

  try {
    const response = await fetch('/api/v1/documents/admin/queue', {
      headers: {
        'Authorization': `Bearer ${tokenManager.getAccessToken()}`
      }
    });
    const documents = await response.json();

    if (!documents.length) {
      container.innerHTML = '<p class="empty-state">Onay bekleyen belge yok.</p>';
      return;
    }

    container.innerHTML = documents.map(doc => `
      <div class="admin-document-card" data-id="${doc.id}">
        <div class="document-header">
          <span>Kullanıcı: ${doc.user_id}</span>
          <span class="document-type">${doc.document_type}</span>
        </div>
        <div class="document-actions">
          <button class="btn-view" data-id="${doc.id}">Görüntüle</button>
          <button class="btn-approve" data-id="${doc.id}">Onayla</button>
          <button class="btn-reject" data-id="${doc.id}">Reddet</button>
        </div>
      </div>
    `).join('');

    // Buton olaylarını bağla
    bindAdminDocumentEvents();
  } catch (error) {
    container.innerHTML = `<p class="error-state">Kuyruk yüklenemedi: ${error.message}</p>`;
  }
}

/**
 * Admin belge olaylarını bağla
 */
function bindAdminDocumentEvents() {
  document.querySelectorAll('.btn-view').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      const docId = e.target.dataset.id;
      const response = await fetch(`/api/v1/documents/admin/documents/${docId}`, {
        headers: {
          'Authorization': `Bearer ${tokenManager.getAccessToken()}`
        }
      });
      const data = await response.json();
      if (data.download_url) {
        window.open(data.download_url, '_blank');
      }
    });
  });

  document.querySelectorAll('.btn-approve').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      const docId = e.target.dataset.id;
      await makeDecision(docId, 'onaylandi');
    });
  });

  document.querySelectorAll('.btn-reject').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      const docId = e.target.dataset.id;
      const reason = prompt('Red gerekçesi:');
      if (reason) {
        await makeDecision(docId, 'reddedildi', reason);
      }
    });
  });
}

/**
 * Belge kararı ver
 */
async function makeDecision(docId, decision, reason = null) {
  try {
    const formData = new FormData();
    formData.append('decision', decision);
    if (reason) formData.append('gerekce', reason);

    const response = await fetch(`/api/v1/documents/admin/documents/${docId}/decision`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${tokenManager.getAccessToken()}`
      },
      body: formData
    });

    if (response.ok) {
      showDocSuccess(`Belge ${decision === 'onaylandi' ? 'onaylandı' : 'reddedildi'}.`);
      loadAdminDocumentQueue();
    } else {
      showDocError('Karar verilemedi.');
    }
  } catch (error) {
    showDocError('Hata: ' + error.message);
  }
}

// Yardımcı fonksiyonlar
function formatStatus(status) {
  const statusMap = {
    'beklemede': 'Beklemede',
    'onaylandi': 'Onaylandı',
    'reddedildi': 'Reddedildi'
  };
  return statusMap[status] || status;
}

function showDocError(message) {
  const el = document.getElementById('docError');
  if (el) {
    el.textContent = message;
    el.classList.remove('hidden');
    el.classList.add('error');
  }
}

function showDocSuccess(message) {
  const el = document.getElementById('docSuccess');
  if (el) {
    el.textContent = message;
    el.classList.remove('hidden');
    el.classList.add('success');
  }
}

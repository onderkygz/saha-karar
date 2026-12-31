/**
 * Saha Karar API İstemcisi (F2)
 * Tüm API çağrılar için merkezi modül.
 */

const API_BASE = (() => {
  const { protocol, hostname, port, origin } = window.location;
  if (hostname.startsWith('app.')) {
    return `${protocol}//api.${hostname.slice(4)}`;
  }
  if (protocol.startsWith('http') && (hostname === 'localhost' || hostname === '127.0.0.1') && port !== '8080' && port !== '8081') {
    return 'https://api.92-6-72-58.sslip.io';
  }
  if (protocol.startsWith('http') && port !== '8080') {
    return origin;
  }
  return 'https://api.92-6-72-58.sslip.io';
})();

/**
 * Token yönetimi
 */
export const tokenManager = {
  getAccessToken() {
    return sessionStorage.getItem('sk_access_token');
  },
  getRefreshToken() {
    return sessionStorage.getItem('sk_refresh_token');
  },
  setTokens(access, refresh) {
    sessionStorage.setItem('sk_access_token', access);
    if (refresh) sessionStorage.setItem('sk_refresh_token', refresh);
  },
  clear() {
    sessionStorage.removeItem('sk_access_token');
    sessionStorage.removeItem('sk_refresh_token');
  },
  isAuthenticated() {
    return !!this.getAccessToken();
  }
};

/**
 * Temel fetch sarmalayıcı
 */
async function request(endpoint, options = {}) {
  const url = `${API_BASE}${endpoint}`;
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers
  };

  // Token ekle
  const token = tokenManager.getAccessToken();
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(url, {
    ...options,
    headers
  });

  // 401 ise token yenilemeyi dene
  if (response.status === 401 && tokenManager.getRefreshToken()) {
    const refreshed = await refreshToken();
    if (refreshed) {
      headers['Authorization'] = `Bearer ${tokenManager.getAccessToken()}`;
      return fetch(url, { ...options, headers });
    }
  }

  return response;
}

/**
 * Token yenileme
 */
async function refreshToken() {
  const refresh = tokenManager.getRefreshToken();
  if (!refresh) return false;

  try {
    const response = await fetch(`${API_BASE}/api/v1/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refresh })
    });

    if (response.ok) {
      const data = await response.json();
      tokenManager.setTokens(data.access_token, data.refresh_token);
      return true;
    }
  } catch (e) {
    console.error('Token yenileme hatası:', e);
  }

  tokenManager.clear();
  return false;
}

/**
 * API metodları
 */
export const api = {
  // Auth
  async register(email, password) {
    const res = await request('/api/v1/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
  },

  async login(email, password) {
    const res = await request('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
    const data = await res.json();
    if (res.ok && data.access_token) {
      tokenManager.setTokens(data.access_token, data.refresh_token);
    }
    return { ok: res.ok, data };
  },

  async me() {
    const res = await request('/api/v1/auth/me');
    const data = await res.json();
    return { ok: res.ok, status: res.status, data };
  },

  async logout() {
    tokenManager.clear();
    window.location.href = '/login.html';
  },

  // Şifre sıfırlama (F2 Adım B)
  async passwordResetRequest(email) {
    const res = await request('/api/v1/auth/password-reset/request', {
      method: 'POST',
      body: JSON.stringify({ email })
    });
    return res.json();
  },

  async passwordResetConfirm(token, newPassword) {
    const res = await request('/api/v1/auth/password-reset/confirm', {
      method: 'POST',
      body: JSON.stringify({ token, new_password: newPassword })
    });
    return res.json();
  },

  // 2FA
  async setup2FA() {
    const res = await request('/api/v1/auth/2fa/setup', { method: 'POST' });
    return res.json();
  },

  async verify2FA(code) {
    const res = await request('/api/v1/auth/2fa/verify', {
      method: 'POST',
      body: JSON.stringify({ code })
    });
    return res.json();
  },

  // Sessions
  async createSession(data) {
    const res = await request('/api/v1/sessions', {
      method: 'POST',
      body: JSON.stringify(data)
    });
    return res.json();
  },

  async getSession(sessionId) {
    const res = await request(`/api/v1/sessions/${sessionId}`);
    return res.json();
  },

  // Geocoding + konum kapısı (F2 Adım B)
  async geocode(address) {
    const res = await request(`/api/v1/geocode/lookup?address=${encodeURIComponent(address)}`);
    if (!res.ok) throw new Error((await res.json()).detail || 'Geocoding başarısız');
    return res.json();
  },

  async verifyLocation(sessionId, lat, lon, accuracy) {
    const res = await request(`/api/v1/sessions/${sessionId}/location`, {
      method: 'POST',
      body: JSON.stringify({ gps_lat: lat, gps_lon: lon, gps_accuracy_m: accuracy })
    });
    return res.json();
  },

  async listSessions(limit = 50, offset = 0) {
    const params = new URLSearchParams({ limit: String(limit), offset: String(offset) });
    const res = await request(`/api/v1/sessions?${params}`);
    const data = await res.json();
    return { ok: res.ok, status: res.status, data };
  },

  async uploadPhoto(sessionId, file, photoType) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('photo_type', photoType);

    const res = await fetch(`${API_BASE}/api/v1/sessions/${sessionId}/vision/upload`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${tokenManager.getAccessToken()}`
      },
      body: formData
    });
    return res.json();
  },

  async saveK1(sessionId, measurements) {
    const res = await request(`/api/v1/sessions/${sessionId}/evidence`, {
      method: 'POST',
      body: JSON.stringify({ measurements })
    });
    return res.json();
  },

  async getReport(sessionId, level, lang, narrate = false) {
    const params = new URLSearchParams({ level, lang, narrate: narrate.toString() });
    const res = await request(`/api/v1/sessions/${sessionId}/report?${params}`);
    return res.json();
  },

  // Documents
  async uploadDocument(file, documentType) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('document_type', documentType);

    const res = await fetch(`${API_BASE}/api/v1/documents/upload`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${tokenManager.getAccessToken()}`
      },
      body: formData
    });
    return res.json();
  },

  async getMyDocuments() {
    const res = await request('/api/v1/documents/me/documents');
    return res.json();
  },

  // KVKK
  async getConsents() {
    const res = await request('/api/v1/kvkk/consents');
    return { ok: res.ok, status: res.status, data: await res.json().catch(() => ({})) };
  },

  async grantConsent(consentType, version = '1.0') {
    const res = await request('/api/v1/kvkk/consents', {
      method: 'POST',
      body: JSON.stringify({ consent_type: consentType, version })
    });
    return { ok: res.ok, status: res.status, data: await res.json().catch(() => ({})) };
  },

  async revokeConsent(consentType) {
    const res = await request(`/api/v1/kvkk/consents/${encodeURIComponent(consentType)}`, {
      method: 'DELETE'
    });
    return { ok: res.ok, status: res.status, data: await res.json().catch(() => ({})) };
  },

  async submitBetaFeedback(category, page, message) {
    const res = await request('/api/v1/beta/feedback', {
      method: 'POST',
      body: JSON.stringify({ category, page, message })
    });
    return { ok: res.ok, status: res.status, data: await res.json().catch(() => ({})) };
  },

  async exportData() {
    const res = await request('/api/v1/kvkk/me/export');
    return res.json();
  },

  async deleteAccount() {
    const res = await request('/api/v1/kvkk/me', { method: 'DELETE' });
    return res.json();
  },

  // Review (Eksper)
  async getReviewQueue() {
    const res = await request('/api/v1/review/queue');
    return res.json();
  },

  async reviewDecision(sessionId, decision, gerekce) {
    const res = await request('/api/v1/review/decide', {
      method: 'POST',
      body: JSON.stringify({ session_id: sessionId, decision, gerekce })
    });
    return { ok: res.ok, status: res.status, data: await res.json() };
  },

  // Admin
  async getTrainingStats() {
    const res = await request('/api/v1/training/stats');
    return { ok: res.ok, status: res.status, data: await res.json() };
  },

  async getTrainingCandidates() {
    const res = await request('/api/v1/training/candidates');
    return { ok: res.ok, status: res.status, data: await res.json() };
  },

  async curateTrainingSample(sampleId, tier, status) {
    const res = await request(`/api/v1/training/curate/${encodeURIComponent(sampleId)}`, {
      method: 'POST',
      body: JSON.stringify({ tier, status })
    });
    return { ok: res.ok, status: res.status, data: await res.json() };
  },

  async getAdminUsers(limit = 100) {
    const res = await request(`/api/v1/admin/users?limit=${limit}`);
    return { ok: res.ok, status: res.status, data: await res.json() };
  },

  async getAdminAuditLog(limit = 100) {
    const res = await request(`/api/v1/admin/audit-log?limit=${limit}`);
    return { ok: res.ok, status: res.status, data: await res.json() };
  }
};

export { API_BASE };

/**
 * Saha Karar API İstemcisi (F2)
 * Tüm API çağrılar için merkezi modül.
 */

const API_BASE = window.location.protocol.startsWith('http') && window.location.port !== '8080'
  ? window.location.origin
  : 'https://api.92-6-72-58.sslip.io';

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
    return res.json();
  },

  async login(email, password) {
    const res = await request('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
    if (res.ok) {
      const data = await res.json();
      tokenManager.setTokens(data.access_token, data.refresh_token);
    }
    return { ok: res.ok, data: await res.json() };
  },

  async logout() {
    tokenManager.clear();
    window.location.href = '/login.html';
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
    return res.json();
  }
};

export { API_BASE };

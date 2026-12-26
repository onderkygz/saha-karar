/**
 * Kimlik Doğrulama Modülü (F2)
 * Kayıt, giriş, 2FA, şifre sıfırlama ekranları.
 */

import { api, tokenManager } from './api.js';

/**
 * Kayıt formunu başlat
 */
export function initRegisterForm() {
  const form = document.getElementById('registerForm');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('registerEmail').value;
    const password = document.getElementById('registerPassword').value;
    const confirmPassword = document.getElementById('registerConfirmPassword').value;

    if (password !== confirmPassword) {
      showAuthError('Şifreler eşleşmiyor.');
      return;
    }

    try {
      showAuthLoading(true);
      const { ok, data } = await api.register(email, password);
      if (ok) {
        showAuthSuccess('Kayıt başarılı! E-posta doğrulama bağlantısı gönderildi.');
        setTimeout(() => {
          window.location.href = '/login.html';
        }, 2000);
      } else {
        showAuthError(formatApiError(data?.detail, 'Kayıt başarısız.'));
      }
    } catch (error) {
      showAuthError('Kayıt hatası: ' + error.message);
    } finally {
      showAuthLoading(false);
    }
  });
}

/**
 * Giriş formunu başlat
 */
export function initLoginForm() {
  const form = document.getElementById('loginForm');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;

    try {
      showAuthLoading(true);
      const { ok, data } = await api.login(email, password);

      if (ok) {
        // 2FA gerekli mi kontrol et
        if (data.requires_2fa) {
          window.location.href = '/2fa.html';
        } else {
          window.location.href = '/dashboard.html';
        }
      } else {
        showAuthError(formatApiError(data?.detail, 'Giriş başarısız.'));
      }
    } catch (error) {
      showAuthError('Giriş hatası: ' + error.message);
    } finally {
      showAuthLoading(false);
    }
  });
}

/**
 * 2FA kurulum sayfasını başlat
 */
export function init2FASetup() {
  const qrContainer = document.getElementById('qrCodeContainer');
  const verifyForm = document.getElementById('verify2FAForm');
  if (!verifyForm) return;

  // QR kodu yükle
  api.setup2FA().then(data => {
    if (data.qr_code) {
      qrContainer.innerHTML = `<img src="${data.qr_code}" alt="2FA QR Kodu" width="200">`;
    }
    // Yedek kodları göster
    const backupCodes = document.getElementById('backupCodes');
    if (backupCodes && data.backup_codes) {
      backupCodes.innerHTML = data.backup_codes.map(c => `<code>${c}</code>`).join('<br>');
    }
  });

  verifyForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const code = document.getElementById('totpCode').value;

    try {
      const result = await api.verify2FA(code);
      if (result.is_verified) {
        showAuthSuccess('2FA başarıyla kuruldu!');
        setTimeout(() => {
          window.location.href = '/dashboard.html';
        }, 1500);
      } else {
        showAuthError('Geçersiz kod.');
      }
    } catch (error) {
      showAuthError('Doğrulama hatası: ' + error.message);
    }
  });
}

/**
 * 2FA giriş sayfasını başlat
 */
export function init2FALogin() {
  const form = document.getElementById('login2FAForm');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const code = document.getElementById('totpLoginCode').value;

    try {
      const result = await api.verify2FA(code);
      if (result.is_verified) {
        window.location.href = '/dashboard.html';
      } else {
        showAuthError('Geçersiz kod.');
      }
    } catch (error) {
      showAuthError('Doğrulama hatası: ' + error.message);
    }
  });
}

/**
 * Şifre sıfırlama formunu başlat
 */
export function initPasswordReset() {
  const form = document.getElementById('passwordResetForm');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('resetEmail').value;

    try {
      showAuthLoading(true);
      await api.passwordResetRequest(email);
      showAuthSuccess('Şifre sıfırlama bağlantısı e-posta adresinize gönderildi.');
    } catch (error) {
      showAuthError('Hata: ' + error.message);
    } finally {
      showAuthLoading(false);
    }
  });
}

/**
 * Çıkış işlemi
 */
export function initLogout() {
  const btn = document.getElementById('logoutBtn');
  if (!btn) return;

  btn.addEventListener('click', async () => {
    await api.logout();
  });
}

// Yardımcı fonksiyonlar
function formatApiError(detail, fallback) {
  if (typeof detail === 'string' && detail.trim()) return detail;
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((d) => (d && (d.msg || d.message)) ? (d.msg || d.message) : JSON.stringify(d)).join(' · ');
  }
  if (detail && typeof detail === 'object') {
    return detail.message || detail.msg || fallback;
  }
  return fallback;
}

function showAuthError(message) {
  const okEl = document.getElementById('authSuccess');
  if (okEl) okEl.classList.add('hidden');
  const el = document.getElementById('authError');
  if (el) {
    el.textContent = message;
    el.classList.remove('hidden');
    el.classList.add('error');
  }
}

function showAuthSuccess(message) {
  const errEl = document.getElementById('authError');
  if (errEl) errEl.classList.add('hidden');
  const el = document.getElementById('authSuccess');
  if (el) {
    el.textContent = message;
    el.classList.remove('hidden');
    el.classList.add('success');
  }
}

function showAuthLoading(loading) {
  const el = document.getElementById('authLoading');
  if (el) {
    el.classList.toggle('hidden', !loading);
  }
}

/**
 * Oturum kontrolü - korumalı sayfalar için
 */
export function requireAuth() {
  if (!tokenManager.isAuthenticated()) {
    window.location.href = '/login.html';
    return false;
  }
  return true;
}

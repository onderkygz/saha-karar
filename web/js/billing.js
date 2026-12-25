/**
 * Abonelik ve Ödeme Modülü (F2)
 * Paket karşılaştırma, deneme sayacı, hesap yükseltme.
 */

import { api, tokenManager } from './api.js';

/**
 * Paket karşılaştırma sayfasını başlat
 */
export function initPricingPage() {
  const container = document.getElementById('pricingCards');
  if (!container) return;

  // Paketleri yükle (API'den veya statik)
  const plans = [
    {
      id: 'alici_deneme',
      name: 'Alıcı Deneme',
      price: 'Ücretsiz',
      duration: '7 gün',
      features: ['L2 rapor', 'Kotalı oturum', 'Temel destek'],
      cta: 'Ücretsiz Başla',
      highlighted: false
    },
    {
      id: 'alici_bireysel',
      name: 'Alıcı (Bireysel)',
      price: '₺---',
      duration: 'Aylık',
      features: ['L2 rapor', 'Artırılmış kota', 'Öncelikli destek'],
      cta: 'Satın Al',
      highlighted: false
    },
    {
      id: 'emlakci',
      name: 'Emlakçı',
      price: '₺---',
      duration: 'Aylık',
      features: ['Çoklu portföy', 'L2/L3 rapor', 'Müşteri paylaşımı', 'Belge zorunlu'],
      cta: 'Satın Al',
      highlighted: true
    },
    {
      id: 'eksper',
      name: 'Eksper',
      price: '₺---',
      duration: 'Aylık',
      features: ['L3 Bilirkişi Ön Raporu', 'Eksper onay kuyruğu', 'K1 ölçüm imzası', 'Belge zorunlu'],
      cta: 'Satın Al',
      highlighted: false
    }
  ];

  container.innerHTML = plans.map(plan => `
    <div class="pricing-card ${plan.highlighted ? 'highlighted' : ''}" data-plan="${plan.id}">
      <h3>${plan.name}</h3>
      <div class="price">${plan.price}</div>
      <div class="duration">${plan.duration}</div>
      <ul class="features">
        ${plan.features.map(f => `<li>${f}</li>`).join('')}
      </ul>
      <button class="btn-cta" data-plan="${plan.id}">${plan.cta}</button>
    </div>
  `).join('');

  // CTA buton olayları
  container.querySelectorAll('.btn-cta').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const planId = e.target.dataset.plan;
      handlePlanSelection(planId);
    });
  });
}

/**
 * Paket seçimi işlemi
 */
function handlePlanSelection(planId) {
  if (!tokenManager.isAuthenticated()) {
    // Kayıt sayfasına yönlendir
    window.location.href = `/register.html?plan=${planId}`;
    return;
  }

  // Ödeme sayfasına yönlendir (sandbox)
  if (planId === 'alici_deneme') {
    window.location.href = `/register.html?plan=${planId}`;
  } else {
    window.location.href = `/checkout.html?plan=${planId}`;
  }
}

/**
 * Deneme sayacını göster (üst çubukta)
 */
export function initTrialCounter() {
  const counter = document.getElementById('trialCounter');
  if (!counter) return;

  // Kullanıcı abonelik bilgisini API'den al
  // Şimdilik statik gösterim
  fetch('/api/v1/auth/me', {
    headers: {
      'Authorization': `Bearer ${tokenManager.getAccessToken()}`
    }
  })
    .then(res => res.json())
    .then(user => {
      if (user.subscription_status === 'trial' && user.trial_ends_at) {
        const endDate = new Date(user.trial_ends_at);
        const now = new Date();
        const daysLeft = Math.ceil((endDate - now) / (1000 * 60 * 60 * 24));

        if (daysLeft > 0) {
          counter.textContent = `Deneme: ${daysLeft} gün kaldı`;
          counter.classList.remove('hidden');
        } else {
          counter.textContent = 'Deneme süresi doldu';
          counter.classList.add('expired');
        }
      }
    })
    .catch(() => {
      counter.classList.add('hidden');
    });
}

/**
 * Ödeme sonucu sayfası
 */
export function initPaymentResult() {
  const params = new URLSearchParams(window.location.search);
  const status = params.get('status');
  const resultContainer = document.getElementById('paymentResult');

  if (!resultContainer) return;

  switch (status) {
    case 'success':
      resultContainer.innerHTML = `
        <div class="payment-success">
          <h2>Ödeme Başarılı</h2>
          <p>Üyeliğiniz aktiflandı.</p>
          <a href="/dashboard.html" class="btn">Panele Git</a>
        </div>
      `;
      break;
    case 'failed':
      resultContainer.innerHTML = `
        <div class="payment-failed">
          <h2>Ödeme Başarısız</h2>
          <p>Ödeme işlemi tamamlanamadı. Lütfen tekrar deneyin.</p>
          <a href="/pricing.html" class="btn">Paketlere Dön</a>
        </div>
      `;
      break;
    case 'pending':
      resultContainer.innerHTML = `
        <div class="payment-pending">
          <h2>Ödeme Beklemede</h2>
          <p>Ödemeniz doğrulanıyor. E-posta ile bilgilendirileceksiniz.</p>
        </div>
      `;
      break;
    default:
      resultContainer.innerHTML = '<p>Bilinmeyen durum.</p>';
  }
}

/**
 * Hesap yükseltme modalı
 */
export function showUpgradeModal() {
  const modal = document.createElement('div');
  modal.className = 'modal';
  modal.innerHTML = `
    <div class="modal-content">
      <h3>Hesabınızı Yükseltin</h3>
      <p>Daha fazla özellik için bir paket seçin:</p>
      <div class="modal-plans">
        <a href="/pricing.html?upgrade=emlakci" class="btn">Emlakçı</a>
        <a href="/pricing.html?upgrade=eksper" class="btn">Eksper</a>
      </div>
      <button class="btn-close" onclick="this.closest('.modal').remove()">Kapat</button>
    </div>
  `;
  document.body.appendChild(modal);
}

/**
 * Abonelik ve Ödeme Modülü (F2 + Veltor Design Master)
 * Paket karşılaştırma, deneme sayacı, hesap yükseltme.
 * Ham fiyat yer tutucuları kaldırıldı; doğrulanmış beta/sandbox bilgileri gösterilir.
 */

import { api, tokenManager } from './api.js';

/**
 * Paket karşılaştırma sayfasını başlat
 */
export function initPricingPage() {
  const container = document.getElementById('pricingCards');
  if (!container) return;

  const plans = [
    {
      id: 'beta_30g',
      badge: 'AKTİF BETA',
      name: 'Kontrollü Beta',
      price: 'Ücretsiz',
      duration: '30 gün · Kredi kartı gerekmez',
      features: [
        'L2 rapor ve kural motoru erişimi',
        '100 m konum kilitli denetim oturumu',
        'KARAR-5 acil bildirim (sınırsız)',
        'KVKK rızalı anonim eğitim desteği'
      ],
      cta: 'Beta Başlat',
      highlighted: true
    },
    {
      id: 'alici_bireysel',
      badge: 'DENEME + BİREYSEL',
      name: 'Alıcı (Bireysel)',
      price: 'Yakında',
      duration: '7 gün ücretsiz deneme',
      features: [
        'L2 anlaşılır karar özeti',
        'Kotalı saha oturumları',
        'Sözlü beyan (K4) ayrıştırması',
        'Ücretlendirme üretimde açıklanır'
      ],
      cta: 'Deneme Hesabı Aç',
      highlighted: false
    },
    {
      id: 'emlakci',
      badge: 'BELGE ZORUNLU',
      name: 'Emlakçı',
      price: 'Yakında',
      duration: 'Sandbox modunda',
      features: [
        'Çoklu portföy oturum yönetimi',
        'L2 / L3 özet paylaşımı',
        'Mesleki belge ibrazı ve onay',
        'Konum doğrulamalı kanıt arşivi'
      ],
      cta: 'Ön Kayıt Ol',
      highlighted: false
    },
    {
      id: 'eksper',
      badge: 'BELGE ZORUNLU',
      name: 'Yetkili Eksper',
      price: 'Yakında',
      duration: 'L3 + HITL',
      features: [
        '7 bölümlü L3 Bilirkişi Ön Raporu',
        'HITL inceleme kuyruğu (audit_log)',
        'K1 cihaz ölçüm eşik doğrulaması',
        'Çevrimdışı Android saha kuyruğu'
      ],
      cta: 'Ön Kayıt Ol',
      highlighted: false
    }
  ];

  container.innerHTML = plans.map((plan) => `
    <div class="pricing-card ${plan.highlighted ? 'highlighted' : ''}" data-plan="${plan.id}">
      <span class="pricing-badge">${plan.badge}</span>
      <h3>${plan.name}</h3>
      <div class="price">${plan.price}</div>
      <div class="duration">${plan.duration}</div>
      <ul class="features">
        ${plan.features.map((f) => `<li>${f}</li>`).join('')}
      </ul>
      <button class="btn-cta" type="button" data-plan="${plan.id}">${plan.cta}</button>
    </div>
  `).join('');

  container.querySelectorAll('.btn-cta').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      const planId = e.currentTarget.dataset.plan;
      handlePlanSelection(planId);
    });
  });
}

/**
 * Paket seçimi işlemi
 */
function handlePlanSelection(planId) {
  if (!tokenManager.isAuthenticated()) {
    window.location.href = `/register.html?plan=${encodeURIComponent(planId)}`;
    return;
  }

  if (planId === 'beta_30g' || planId === 'alici_bireysel' || planId === 'alici_deneme') {
    window.location.href = `/dashboard.html`;
  } else {
    window.location.href = `/documents.html?upgrade=${encodeURIComponent(planId)}`;
  }
}

/**
 * Deneme sayacını göster (üst çubukta)
 */
export function initTrialCounter() {
  const counter = document.getElementById('trialCounter');
  if (!counter) return;

  api.me()
    .then((res) => {
      const user = res && res.data ? res.data : res;
      if (user && user.subscription_status === 'trial' && user.trial_ends_at) {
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

// @ts-check
const { test, expect } = require('@playwright/test');

/**
 * Sayfa Erişilebilirlik Testleri (F2)
 * Tüm sayfaların yüklendiğini ve temel elementlerin olduğunu doğrular.
 */

const publicPages = [
  { path: '/', title: 'Saha Karar' },
  { path: '/login.html', title: 'Giriş' },
  { path: '/register.html', title: 'Kayıt' },
  { path: '/pricing.html', title: 'Paketler' },
  { path: '/password-reset.html', title: 'Şifre' },
];

for (const { path, title } of publicPages) {
  test(`Sayfa yüklenir: ${path}`, async ({ page }) => {
    await page.goto(path);
    await expect(page).toHaveTitle(new RegExp(title));
  });
}

const authPages = [
  { path: '/dashboard.html' },
  { path: '/documents.html' },
  { path: '/new-inspection.html' },
  { path: '/report.html' },
  { path: '/profile.html' },
  { path: '/settings.html' },
  { path: '/admin.html' },
];

for (const { path } of authPages) {
  test(`Korumalı sayfa yönlendirir: ${path}`, async ({ page }) => {
    await page.goto(path);
    // Token yoksa login'e yönlendirmeli
    await expect(page).toHaveURL(/login\.html/);
  });
}

test('Landing page hero section görünür', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('.hero')).toBeVisible();
  await expect(page.locator('.hero h1')).toContainText('AI');
});

test('Landing page feature grid 4 kart', async ({ page }) => {
  await page.goto('/');
  const cards = page.locator('.feature-card');
  await expect(cards).toHaveCount(4);
});

test('Login form elementleri mevcut', async ({ page }) => {
  await page.goto('/login.html');
  await expect(page.locator('#loginEmail')).toBeVisible();
  await expect(page.locator('#loginPassword')).toBeVisible();
  await expect(page.locator('button[type="submit"]')).toContainText('Giriş');
});

test('Register form KVKK onayları mevcut', async ({ page }) => {
  await page.goto('/register.html');
  await expect(page.locator('#agreeTerms')).toBeVisible();
  await expect(page.locator('#agreeKVKK')).toBeVisible();
});

test('Pricing page 4 paket kartı', async ({ page }) => {
  await page.goto('/pricing.html');
  await expect(page.locator('.pricing-card')).toHaveCount(4);
});

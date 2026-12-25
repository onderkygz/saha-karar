// @ts-check
const { test, expect } = require('@playwright/test');

/**
 * Konsol Hata Testleri (F2)
 * Tüm sayfalarda 0 konsol hatası doğrulaması.
 */

const pagesToTest = [
  '/',
  '/login.html',
  '/register.html',
  '/pricing.html',
  '/password-reset.html',
];

for (const path of pagesToTest) {
  test(`Konsol hatası yok: ${path}`, async ({ page }) => {
    const errors = [];

    page.on('console', (msg) => {
      if (msg.type() === 'error') {
        errors.push(msg.text());
      }
    });

    page.on('pageerror', (err) => {
      errors.push(err.message);
    });

    await page.goto(path);
    await page.waitForLoadState('networkidle');

    // Konsol hatası olmamalı
    expect(errors).toHaveLength(0);
  });
}

test('Korumalı sayfa: login redirect sonrası konsol hatası yok', async ({ page }) => {
  const errors = [];

  page.on('console', (msg) => {
    if (msg.type() === 'error') {
      errors.push(msg.text());
    }
  });

  await page.goto('/dashboard.html');
  await page.waitForLoadState('networkidle');

  // Login'e redirect olduysa orada hata olmamalı
  expect(errors).toHaveLength(0);
});

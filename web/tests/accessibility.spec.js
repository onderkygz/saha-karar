// @ts-check
const { test, expect } = require('@playwright/test');

/**
 * Erişilebilirlik Testleri (F2)
 * WCAG 2.2 AA temel kontroller.
 */

const pagesToTest = [
  '/',
  '/login.html',
  '/register.html',
  '/pricing.html',
];

for (const path of pagesToTest) {
  test(`Skip link mevcut: ${path}`, async ({ page }) => {
    await page.goto(path);

    const skipLink = page.locator('.skip-link');
    await expect(skipLink).toBeAttached();
    await expect(skipLink).toHaveAttribute('href', '#main-content');
  });

  test(`Lang attribute mevcut: ${path}`, async ({ page }) => {
    await page.goto(path);

    const html = page.locator('html');
    await expect(html).toHaveAttribute('lang', 'tr');
  });

  test(`Tüm input'lar label'a sahip: ${path}`, async ({ page }) => {
    await page.goto(path);

    const inputs = page.locator('input:not([type="hidden"]), select, textarea');
    const count = await inputs.count();

    for (let i = 0; i < count; i++) {
      const input = inputs.nth(i);
      const id = await input.getAttribute('id');

      if (id) {
        const label = page.locator(`label[for="${id}"]`);
        await expect(label).toBeAttached();
      }
    }
  });

  test(`Tüm img'ler alt text içerir: ${path}`, async ({ page }) => {
    await page.goto(path);

    const images = page.locator('img');
    const count = await images.count();

    for (let i = 0; i < count; i++) {
      const img = images.nth(i);
      const alt = await img.getAttribute('alt');
      expect(alt).not.toBeNull();
    }
  });

  test(`Form submit butonları erişilebilir: ${path}`, async ({ page }) => {
    await page.goto(path);

    const submitButtons = page.locator('button[type="submit"]');
    const count = await submitButtons.count();

    for (let i = 0; i < count; i++) {
      const btn = submitButtons.nth(i);
      await expect(btn).toBeVisible();

      const text = await btn.textContent();
      expect(text?.trim().length).toBeGreaterThan(0);
    }
  });
}

test('Landing page: heading hiyerarşisi doğru', async ({ page }) => {
  await page.goto('/');

  // Tek bir h1 olmalı
  const h1Count = await page.locator('h1').count();
  expect(h1Count).toBe(1);
});

test('Landing page: navigasyon ARIA label', async ({ page }) => {
  await page.goto('/');

  const nav = page.locator('nav');
  // Nav varsa aria-label veya iç içe heading olmalı
  if (await nav.count() > 0) {
    const ariaLabel = await nav.first().getAttribute('aria-label');
    const hasHeading = await nav.first().locator('h1, h2, h3, h4, h5, h6').count();

    expect(ariaLabel || hasHeading > 0).toBeTruthy();
  }
});

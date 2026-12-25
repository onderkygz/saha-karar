// @ts-check
const { test, expect } = require('@playwright/test');

/**
 * Responsive Testleri (F2)
 * 390px, 768px, 1440px ekran boyutlarında sayfa doğrulaması.
 */

const viewports = [
  { name: 'mobile', width: 390, height: 844 },
  { name: 'tablet', width: 768, height: 1024 },
  { name: 'desktop', width: 1440, height: 900 },
];

const pagesToTest = [
  '/',
  '/login.html',
  '/register.html',
  '/pricing.html',
];

for (const { name, width, height } of viewports) {
  for (const path of pagesToTest) {
    test(`${name} (${width}px): ${path} yatay taşma yok`, async ({ page }) => {
      await page.setViewportSize({ width, height });
      await page.goto(path);

      // Yatay taşma kontrolü
      const bodyWidth = await page.evaluate(() => document.body.scrollWidth);
      const viewportWidth = await page.evaluate(() => window.innerWidth);

      expect(bodyWidth).toBeLessThanOrEqual(viewportWidth);
    });
  }
}

test('Mobile: hero tek sütun', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');

  const hero = page.locator('.hero');
  const gridStyle = await hero.evaluate((el) =>
    window.getComputedStyle(el).gridTemplateColumns
  );

  // Tek sütun olmalı (1 değer)
  const columns = gridStyle.split(' ').filter(c => c.trim());
  expect(columns.length).toBe(1);
});

test('Desktop: hero iki sütun', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/');

  const hero = page.locator('.hero');
  const gridStyle = await hero.evaluate((el) =>
    window.getComputedStyle(el).gridTemplateColumns
  );

  // İki sütun olmalı
  const columns = gridStyle.split(' ').filter(c => c.trim());
  expect(columns.length).toBe(2);
});

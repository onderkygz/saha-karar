// @ts-check
const { defineConfig, devices } = require('@playwright/test');

/**
 * Playwright konfigürasyonu (F2)
 * @see https://playwright.dev/docs/test-configuration
 */
module.exports = defineConfig({
  testDir: './tests',
  /* Test dosyalarını paralel çalıştır */
  fullyParallel: true,
  /* CI'da test.only bırakmayı engelle */
  forbidOnly: !!process.env.CI,
  /* Başarısız olursa tekrar dene */
  retries: process.env.CI ? 2 : 0,
  /* Worker sayısı */
  workers: process.env.CI ? 1 : undefined,
  /* Raporlayıcı */
  reporter: 'html',

  use: {
    /* Base URL */
    baseURL: process.env.BASE_URL || 'https://app.92-6-72-58.sslip.io',
    /* Trace toplayıcı */
    trace: 'on-first-retry',
    /* Ekran görüntüsü */
    screenshot: 'only-on-failure',
    /* Video */
    video: 'retain-on-failure',
  },

  /* Test projeleri */
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'mobile-chrome',
      use: { ...devices['Pixel 5'] },
    },
    {
      name: 'tablet',
      use: {
        viewport: { width: 768, height: 1024 },
      },
    },
  ],

  /* Web sunucusu (lokal test için) */
  webServer: process.env.CI ? undefined : {
    command: 'npx http-server . -p 8080',
    url: 'http://127.0.0.1:8080',
    reuseExistingServer: !process.env.CI,
  },
});

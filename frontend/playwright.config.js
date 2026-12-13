import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',
  use: {
    baseURL: 'http://localhost:3001',
    trace: 'on-first-retry',
  },
  projects: [
    {
      name: 'e2e',
      testMatch: /.*\.spec\.js/,
      use: { browserName: 'chromium' },
    },
    {
      name: 'a11y',
      testMatch: /.*\.a11y\.spec\.js/, // Отдельный проект для доступности
      use: { browserName: 'chromium' },
    },
  ],
});

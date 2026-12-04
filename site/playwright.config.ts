import { defineConfig, devices } from '@playwright/test';

// End-to-end checks on the production stack (make prod, then make e2e): the nginx, the API and the apps
// a visitor gets, with the real limits and headers.
export default defineConfig({
  testDir: 'e2e',
  testMatch: '**/*.e2e.ts',
  timeout: 60_000,
  workers: 2,
  reporter: 'list',
  use: {
    baseURL: process.env['E2E_URL'] ?? 'http://127.0.0.1:8050',
    ...devices['Desktop Chrome'],
  },
});

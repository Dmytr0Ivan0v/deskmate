import { test as base, expect, type Page } from '@playwright/test';

// Every test comes as a visitor of its own address. The web container limits per address and takes it from
// X-Real-IP of the host, as the host nginx sends it; without this, a full run would trip its own limits.
export const test = base.extend<{ visitor: void }>({
  visitor: [
    async ({ context }, use, info) => {
      // a test id starts with its file's hash, so the whole id goes into the address
      let n = info.retry;
      for (const char of info.testId) n = (n * 31 + char.charCodeAt(0)) & 0xffff;
      await context.setExtraHTTPHeaders({ 'X-Real-IP': `10.77.${n >> 8}.${n & 255}` });
      await use();
    },
    { auto: true },
  ],
});

export { expect };

// errors in the console, a broken script and a CSP refusal among them
export function watchErrors(page: Page): string[] {
  const errors: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text());
  });
  page.on('pageerror', (e) => errors.push(e.message));
  return errors;
}

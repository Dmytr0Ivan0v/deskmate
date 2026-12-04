import AxeBuilder from '@axe-core/playwright';
import { expect, test, watchErrors } from './visitor';

// the apps are checked inside the outer page too: axe goes into the frames
const PAGES = ['/', '/uk/', '/mini/?school=maple&lang=en', '/mini/?school=harbor&lang=uk', '/dashboard/?lang=en'];

for (const path of PAGES) {
  test.describe(path, () => {
    test('opens without console errors', async ({ page }) => {
      const errors = watchErrors(page);
      const response = await page.goto(path);
      expect(response?.status()).toBe(200);
      await expect(page.locator('h1').first()).toBeVisible();
      await page.waitForLoadState('networkidle');
      expect(errors).toEqual([]);
    });

    test('has no horizontal scroll on a 400 px phone', async ({ page }) => {
      await page.setViewportSize({ width: 400, height: 850 });
      await page.goto(path);
      await page.waitForLoadState('networkidle');
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(overflow).toBeLessThanOrEqual(0);
    });

    for (const theme of ['dark', 'light']) {
      test(`has no serious accessibility violations in the ${theme} theme`, async ({ page }) => {
        await page.addInitScript((t) => localStorage.setItem('theme', t), theme);
        await page.goto(path);
        await page.waitForLoadState('networkidle');
        const { violations } = await new AxeBuilder({ page }).analyze();
        const serious = violations
          .filter((v) => v.impact === 'serious' || v.impact === 'critical')
          .map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(' ')).slice(0, 3).join(', ')}`);
        expect(serious).toEqual([]);
      });
    }
  });
}

test('an unknown address gets the 404 page', async ({ page }) => {
  const response = await page.goto('/no-such-page/');
  expect(response?.status()).toBe(404);
  await expect(page.getByRole('heading', { name: '404' })).toBeVisible();
});

test('each part has the frame policy it needs', async ({ request }) => {
  const policy = async (path: string) => (await request.get(path)).headers()['content-security-policy'] ?? '';
  expect(await policy('/')).toContain("frame-ancestors 'none'");
  expect(await policy('/mini/?school=maple')).toContain("frame-ancestors 'self' https://web.telegram.org");
  expect(await policy('/dashboard/')).toContain("frame-ancestors 'self';");
});

test('the windows on the page hold the real apps', async ({ page }) => {
  await page.goto('/');
  await expect(page.frameLocator('#student iframe').getByRole('button', { name: 'Start the test' })).toBeVisible();
  await page.locator('#teacher').scrollIntoViewIfNeeded();
  await expect(page.frameLocator('#teacher iframe').getByRole('button', { name: 'Open a demo school' })).toBeVisible();
});

test('a phone gets a link to the dashboard, not the window', async ({ page }) => {
  await page.setViewportSize({ width: 400, height: 850 });
  await page.goto('/');
  await page.locator('#teacher').scrollIntoViewIfNeeded();
  await expect(page.locator('#teacher .narrow a')).toBeVisible();
  await expect(page.locator('#teacher iframe')).not.toHaveAttribute('src');
});

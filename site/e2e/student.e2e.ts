import { expect, test } from './visitor';

test('a test ends with a level, a PDF and a line in the live log', async ({ page }) => {
  await page.goto('/mini/?school=harbor&lang=en');
  await page.getByRole('button', { name: 'Start the test' }).click();
  for (let i = 1; i <= 15; i += 1) {
    await expect(page.getByText(`Question ${i} of 15`)).toBeVisible();
    await page.locator('.option').first().click();
    await page.getByRole('button', { name: i === 15 ? 'Finish' : 'Next' }).click();
  }
  await expect(page.getByRole('heading', { name: 'Your level' })).toBeVisible();

  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('link', { name: 'Download PDF' }).click(),
  ]);
  expect(download.suggestedFilename()).toMatch(/^harbor.*\.pdf$/);

  await page.goto('/');
  await expect(page.locator('.journal ol')).toContainText(/pdf (A1|A2|B1|B2|C1) -> download/);
});

test('a card turns over and has an AI voice', async ({ page, request }) => {
  await page.goto('/mini/?school=maple&lang=en');
  await page.getByRole('button', { name: 'Open decks' }).click();
  await page.getByRole('button', { name: /First words/ }).click();
  await page.getByRole('button', { name: 'Show the meaning' }).click();
  await expect(page.locator('.back .translation')).toHaveText('яблуко');
  await expect(page.getByText('The voice is AI-generated.')).toBeVisible();
  expect((await request.get('/audio/apple.mp3')).headers()['content-type']).toBe('audio/mpeg');
});

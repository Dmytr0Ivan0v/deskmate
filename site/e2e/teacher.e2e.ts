import { expect, test } from './visitor';

const QUIZ = `Name: Quick check
Question: She ___ to school every day.
Answer: A. go
Answer: B. goes
Correct: B
`;

test('a sandbox takes a test file and a deck of its own', async ({ page }) => {
  await page.goto('/dashboard/?lang=en');
  await page.getByRole('button', { name: 'Open a demo school' }).click();
  await expect(page.getByText('min left')).toBeVisible();
  await expect(page.getByRole('link', { name: 'Open' })).toHaveAttribute('href', /school=demo-[0-9a-f]{8}/);

  await page.getByRole('button', { name: 'Tests' }).click();
  const file = page.locator('input[type=file]');
  await file.setInputFiles({ name: 'broken.txt', mimeType: 'text/plain', buffer: Buffer.from('Question: no answers\n') });
  await expect(page.getByRole('status')).toContainText(/^Line \d+:/);
  await file.setInputFiles({ name: 'quick.txt', mimeType: 'text/plain', buffer: Buffer.from(QUIZ) });
  await expect(page.getByRole('status')).toHaveText('"Quick check" is the current test now.');

  await page.getByRole('button', { name: 'Decks' }).click();
  await page.getByLabel('Deck name').fill('Kitchen');
  await page.getByLabel('Cards').fill('spoon - ложка\nkettle - чайник');
  await page.getByRole('button', { name: 'Add deck' }).click();
  await expect(page.getByRole('status')).toHaveText('"Kitchen" is in the student app now.');
  await expect(page.getByRole('row', { name: /Kitchen/ })).toContainText('2');
});

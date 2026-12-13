import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test('на главных экранах нет нарушений доступности', async ({ page }) => {
  // Проверяем главную страницу
  await page.goto('/');
  await page.waitForSelector('.spot-card, .state--empty, .state--error');

  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
    .analyze();

  expect(results.violations).toEqual([]);
});

import { test, expect } from '@playwright/test';

test('пользователь может открыть главную страницу и увидеть места', async ({ page }) => {
  await page.goto('/');

  // Ждем, пока загрузится список мест или появится сообщение, что их нет
  const listOrEmpty = page.locator('.spot-card, .state--empty');
  await expect(listOrEmpty.first()).toBeVisible({ timeout: 5000 });
});

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { useAuthStore } from '@/stores/auth.js';

// Фейковый JWT токен, где payload содержит sub (id пользователя)
const ACCESS = `header.${btoa(JSON.stringify({ sub: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1' }))}.signature`;

const tokenResponse = () =>
  new Response(JSON.stringify({ access_token: ACCESS, refresh_token: 'r2', expires_in: 900 }), {
    status: 200,
    headers: { 'Content-Type': 'application/json' },
  });

describe('обновление маркера', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    localStorage.setItem('parking.refresh', 'r');
  });

  afterEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
  });

  it('три одновременных запроса делают одно обновление', async () => {
    const spy = vi.spyOn(globalThis, 'fetch').mockImplementation(async () => tokenResponse());
    const store = useAuthStore();

    // Вызываем обновление 3 раза одновременно
    await Promise.all([store.refresh(), store.refresh(), store.refresh()]);

    const refreshCalls = spy.mock.calls.filter(([url]) => url.includes('/auth/refresh'));
    // Проверяем, что запрос к серверу ушел только 1 раз
    expect(refreshCalls).toHaveLength(1);
    expect(localStorage.getItem('parking.refresh')).toBe('r2');
  });

  it('отказ сети при обновлении не удаляет обновляющий маркер', async () => {
    // Симулируем падение сети
    vi.spyOn(globalThis, 'fetch').mockRejectedValue(new TypeError('Failed to fetch'));
    const store = useAuthStore();

    await expect(store.refresh()).rejects.toMatchObject({ status: 0 });
    // Токен должен остаться в localStorage
    expect(localStorage.getItem('parking.refresh')).toBe('r');
  });
});

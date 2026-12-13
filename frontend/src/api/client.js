// src/api/client.js
import { useAuthStore } from '@/stores/auth.js';
import { ApiError, ValidationError } from './errors.js';
import { ApiError } from './errors.js';
import { validateResponse } from './validate.js';

// Относительный адрес: прокси Vite (и nginx в будущем) перенаправит /api на сервис
const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '/api';
const TIMEOUT_MS = 10_000;

/**
 * Единая точка для всех обращений к API.
 */
export async function request(
  path,
  { method = 'GET', body, schema, auth = true, retried = false, idempotencyKey } = {},
) {
  const authStore = useAuthStore();
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);

  const headers = { Accept: 'application/json' };
  if (body) headers['Content-Type'] = 'application/json';
  if (auth) headers.Authorization = `Bearer ${await authStore.accessToken()}`;
  if (idempotencyKey) headers['Idempotency-Key'] = idempotencyKey;

  let response;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });
  } catch (caught) {
    throw new ApiError(0, {
      type: 'network',
      title: caught.name === 'AbortError' ? 'Сервер не ответил' : 'Нет связи с сервером',
    });
  } finally {
    clearTimeout(timer);
  }

  if (response.status === 401 && auth && !retried) {
    // Одна общая попытка обновления токена, затем повтор
    await authStore.refresh();
    return request(path, { method, body, schema, auth, retried: true, idempotencyKey });
  }

  if (!response.ok) {
    const isProblem = response.headers.get('Content-Type')?.includes('application/problem+json');
    if (!isProblem && response.status >= 500) {
      throw new ApiError(response.status, { type: 'unavailable', title: 'Сервер недоступен' });
    }
    const problem = await response.json().catch(() => ({}));
    if (response.status === 422) {
        throw new ValidationError(problem);
    }
    throw new ApiError(response.status, problem);
  }

  if (response.status === 204) return null;

  const payload = await response.json();
  return schema ? validateResponse(schema, payload) : payload;
}

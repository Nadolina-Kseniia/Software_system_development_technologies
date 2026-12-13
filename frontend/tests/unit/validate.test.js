import { describe, it, expect } from 'vitest';
import { validateResponse } from '@/api/validate.js';
import { ContractError } from '@/api/errors.js';

describe('Проверка схем', () => {
  it('должна выбрасывать ошибку при неверной структуре', () => {
    // Мы передаем объект { id: 'x' }, но схема требует наличия других полей
    expect(() => validateResponse('Reservation', { id: 'x' })).toThrow(ContractError);
  });

  it('должна пропускать правильную структуру', () => {
    const correctReservation = {
      id: '123e4567-e89b-12d3-a456-426614174000',
      spot_id: '123e4567-e89b-12d3-a456-426614174001',
      user_id: '123e4567-e89b-12d3-a456-426614174002',
      starts_at: '2026-12-01T09:00:00Z',
      ends_at: '2026-12-01T10:00:00Z',
      status: 'active',
      created_at: '2026-12-01T08:00:00Z'
    };
    expect(() => validateResponse('Reservation', correctReservation)).not.toThrow();
  });
});

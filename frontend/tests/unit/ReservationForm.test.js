import { mount, flushPromises } from '@vue/test-utils';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import ReservationForm from '@/components/ReservationForm.vue';
import { createReservation } from '@/api/reservations.js';
import { ValidationError } from '@/api/errors.js'; // <-- ДОБАВЛЕН ИМПОРТ

vi.mock('@/api/reservations.js', () => ({
  createReservation: vi.fn(),
}));

describe('ReservationForm', () => {
  const props = {
    spot: { id: 'spot-1', code: 'P-1' },
    date: '2026-12-01',
  };

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('блокирует кнопку во время отправки', async () => {
    createReservation.mockReturnValue(new Promise(() => {}));
    const wrapper = mount(ReservationForm, { props });

    // Заполняем поля, чтобы не было ошибки преобразования времени
    await wrapper.find('#starts-at').setValue('10:00');
    await wrapper.find('#ends-at').setValue('12:00');

    await wrapper.find('form').trigger('submit');
    await flushPromises();

    const button = wrapper.find('button[type="submit"]');
    expect(button.attributes('disabled')).toBeDefined();
    expect(button.text()).toContain('Отправка...');
  });

  it('показывает ошибки 422 у соответствующих полей', async () => {
    // <-- ИСПОЛЬЗУЕМ ValidationError ЗДЕСЬ
    createReservation.mockRejectedValue(
      new ValidationError({
        errors: [{ field: 'starts_at', message: 'Время начала в прошлом' }],
      })
    );
    createReservation.mockRejectedValue({
      status: 422,
      fields: [{ field: 'starts_at', message: 'Время начала в прошлом' }],
    });
    const wrapper = mount(ReservationForm, { props });

    await wrapper.find('#starts-at').setValue('10:00');
    await wrapper.find('#ends-at').setValue('12:00');

    await wrapper.find('form').trigger('submit');
    await flushPromises();

    expect(wrapper.text()).toContain('Время начала в прошлом');
  });

  it('показывает общую ошибку, если нет привязки к полям', async () => {
    createReservation.mockRejectedValue({
      status: 409,
      userMessage: 'Место уже занято',
      fields: []
    });
    const wrapper = mount(ReservationForm, { props });

    await wrapper.find('#starts-at').setValue('10:00');
    await wrapper.find('#ends-at').setValue('12:00');

    await wrapper.find('form').trigger('submit');
    await flushPromises();

    expect(wrapper.emitted('failed')).toBeTruthy();
    expect(wrapper.emitted('failed')[0][0].status).toBe(409);
  });
});

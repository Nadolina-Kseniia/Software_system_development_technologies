import { mount } from '@vue/test-utils';
import { describe, it, expect } from 'vitest';
import ParkingSpotCard from '@/components/ParkingSpotCard.vue';

describe('ParkingSpotCard', () => {
  it('отрисовывает код места и статус', () => {
    const wrapper = mount(ParkingSpotCard, {
      props: { spot: { id: '1', code: 'P-1', kind: 'standard', is_available: true } },
    });

    expect(wrapper.text()).toContain('P-1');
    expect(wrapper.text()).toContain('Свободно');
    expect(wrapper.find('button').attributes('disabled')).toBeUndefined();
  });

  it('блокирует кнопку, если место занято', () => {
    const wrapper = mount(ParkingSpotCard, {
      props: { spot: { id: '1', code: 'P-1', kind: 'standard', is_available: false } },
    });

    expect(wrapper.text()).toContain('Занято');
    expect(wrapper.find('button').attributes('disabled')).toBeDefined();
  });

  it('испускает событие book при нажатии', async () => {
    const spot = { id: '1', code: 'P-1', kind: 'standard', is_available: true };
    const wrapper = mount(ParkingSpotCard, { props: { spot } });

    await wrapper.find('button').trigger('click');
    expect(wrapper.emitted('book')).toBeTruthy();
    expect(wrapper.emitted('book')[0][0]).toEqual(spot);
  });
});

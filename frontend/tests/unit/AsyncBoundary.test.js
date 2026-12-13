import { mount } from '@vue/test-utils';
import { describe, it, expect } from 'vitest';
import AsyncBoundary from '@/components/AsyncBoundary.vue';

describe('AsyncBoundary', () => {
  it('показывает признак загрузки', () => {
    const wrapper = mount(AsyncBoundary, { props: { isLoading: true } });

    expect(wrapper.text()).toContain('Загрузка');
    expect(wrapper.find('[role="status"]').exists()).toBe(true);
  });

  it('отличает пустой результат от ошибки', () => {
    const empty = mount(AsyncBoundary, {
      props: { isEmpty: true, emptyMessage: 'На эту дату мест нет' },
    });
    const failed = mount(AsyncBoundary, {
      props: { error: { userMessage: 'Нет связи с сервером', isRetryable: true } },
    });

    expect(empty.text()).toContain('На эту дату мест нет');
    expect(failed.text()).toContain('Нет связи с сервером');
    expect(failed.find('button').exists()).toBe(true);     // повтор предложен
    expect(empty.find('button').exists()).toBe(false);     // повторять нечего
  });

  it('не предлагает повтор для ошибки, которую повтор не исправит', () => {
    const wrapper = mount(AsyncBoundary, {
      props: { error: { userMessage: 'Бронь слишком длинная', isRetryable: false } },
    });

    expect(wrapper.find('button').exists()).toBe(false);
  });

  it('показывает код обращения, если он есть', () => {
    const wrapper = mount(AsyncBoundary, {
      props: { error: { userMessage: 'Ошибка', requestId: '3f1c8a92' } },
    });

    expect(wrapper.text()).toContain('3f1c8a92');
  });
});

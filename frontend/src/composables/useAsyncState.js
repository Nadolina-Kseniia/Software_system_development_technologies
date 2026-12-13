// src/composables/useAsyncState.js
import { ref, shallowRef } from 'vue';

/**
 * Four screen states in one place: idle, loading, success, failure.
 *
 * Every screen needs all four. Writing them per screen means three of them
 * get forgotten on the third screen.
 */
export function useAsyncState(loader) {
  const data = shallowRef(null);
  const error = ref(null);
  const isLoading = ref(false);

  async function run(...args) {
    isLoading.value = true;
    error.value = null;
    try {
      data.value = await loader(...args);
    } catch (caught) {
      error.value = caught;
      data.value = null;
    } finally {
      isLoading.value = false;
    }
  }

  return { data, error, isLoading, run };
}

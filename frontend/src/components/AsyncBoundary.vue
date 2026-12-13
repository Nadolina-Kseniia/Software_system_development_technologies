<!-- src/components/AsyncBoundary.vue -->
<script setup>
// Props are used in the template only; assigning them to an unused
// variable would fail the linter (no-unused-vars)
defineProps({
  isLoading: Boolean,
  error: { type: Object, default: null },
  isEmpty: Boolean,
  emptyMessage: { type: String, default: 'Ничего не найдено' },
});
defineEmits(['retry']);
</script>

<template>
  <div v-if="isLoading" class="state state--loading" role="status" aria-live="polite">
    Загрузка…
  </div>

  <div v-else-if="error" class="state state--error" role="alert">
    <p>{{ error.userMessage }}</p>
    <p v-if="error.requestId" class="state__detail">
      Код обращения: <code>{{ error.requestId }}</code>
    </p>
    <button v-if="error.isRetryable" type="button" @click="$emit('retry')">
      Повторить
    </button>
  </div>

  <div v-else-if="isEmpty" class="state state--empty">
    <slot name="empty">{{ emptyMessage }}</slot>
  </div>

  <slot v-else />
</template>

<style scoped>
/* Немного базовых стилей, чтобы состояния было видно */
.state {
  padding: 1rem;
  margin: 1rem 0;
  border-radius: 4px;
}
.state--loading {
  color: #666;
}
.state--error {
  background-color: #fee;
  color: #c00;
  border: 1px solid #fcc;
}
.state--empty {
  color: #666;
  text-align: center;
}
.state__detail {
  font-size: 0.875rem;
}
</style>

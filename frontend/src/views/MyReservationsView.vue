<script setup>
import { useAsyncState } from '@/composables/useAsyncState.js';
import { fetchMyReservations, cancelReservation } from '@/api/reservations.js';
import AsyncBoundary from '@/components/AsyncBoundary.vue';

const { data, error, isLoading, run } = useAsyncState(fetchMyReservations);
run();

async function handleCancel(id) {
  if (!confirm('Вы уверены, что хотите отменить бронь?')) return;
  try {
    await cancelReservation(id);
    run(); // Обновить список
  } catch (e) {
    alert(e.userMessage || 'Ошибка отмены');
  }
}
</script>

<template>
  <main class="container">
    <h1>Мои брони</h1>

    <AsyncBoundary
      :is-loading="isLoading"
      :error="error"
      :is-empty="data?.items?.length === 0"
      @retry="run"
    >
      <template #empty>
        <p>У вас пока нет броней.</p>
        <router-link to="/">Выбрать место</router-link>
      </template>

      <ul class="reservation-list">
        <li v-for="res in data.items" :key="res.id" class="reservation-card">
          <div>
            <strong>Место: {{ res.spot_code || res.spot_id }}</strong>
            <p>Начало: {{ new Date(res.starts_at).toLocaleString() }}</p>
            <p>Окончание: {{ new Date(res.ends_at).toLocaleString() }}</p>
            <p>Статус: <strong>{{ res.status }}</strong></p>
          </div>
          <button
            v-if="res.status === 'active'"
            @click="handleCancel(res.id)"
            class="btn-cancel"
          >
            Отменить
          </button>
        </li>
      </ul>
    </AsyncBoundary>
  </main>
</template>

<style scoped>
.container { max-width: 800px; margin: 0 auto; padding: 20px; }
.reservation-list { list-style: none; padding: 0; }
.reservation-card { display: flex; justify-content: space-between; border: 1px solid #ccc; padding: 15px; margin-bottom: 10px; border-radius: 4px; }
.btn-cancel { background: #ff4d4f; color: white; border: none; padding: 8px 16px; cursor: pointer; border-radius: 4px; height: fit-content; }
</style>

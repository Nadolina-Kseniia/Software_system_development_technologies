<script setup>
import { ref, watch, computed } from 'vue';
import { useAsyncState } from '@/composables/useAsyncState.js';
import { fetchParkingSpots } from '@/api/parkingSpots.js';
import AsyncBoundary from '@/components/AsyncBoundary.vue';
import ParkingSpotCard from '@/components/ParkingSpotCard.vue';
import ReservationForm from '@/components/ReservationForm.vue';
import { todayLocal } from '@/utils/dates.js';

const date = ref(todayLocal());
const { data, error, isLoading, run } = useAsyncState(fetchParkingSpots);

watch(date, (value) => run(value), { immediate: true });

const spots = computed(() => data.value?.items ?? []);
const available = computed(() => spots.value.filter((s) => s.is_available));
const hasNoSpots = computed(() => spots.value.length === 0);

const selectedSpot = ref(null);
const notice = ref('');
const formError = ref(null);

function openForm(spot) {
  selectedSpot.value = spot;
  notice.value = '';
  formError.value = null;
}

function onCreated() {
  selectedSpot.value = null;
  notice.value = 'Бронь создана';
  run(date.value);
}
</script>

<template>
  <main class="container">
    <h1>Свободные места</h1>

    <div class="controls">
      <label for="date">Дата</label>
      <input id="date" v-model="date" type="date" />
    </div>

    <p v-if="notice" class="notice" role="alert">{{ notice }}</p>
    <p v-if="formError" class="error" role="alert">{{ formError.userMessage }}</p>

    <ReservationForm
      v-if="selectedSpot"
      :key="selectedSpot.id"
      :spot="selectedSpot"
      :date="date"
      @created="onCreated"
      @failed="(caught) => (formError = caught)"
      @cancel="selectedSpot = null"
    />

    <AsyncBoundary
      :is-loading="isLoading"
      :error="error"
      :is-empty="available.length === 0"
      @retry="run(date)"
    >
      <template #empty>
        <div v-if="hasNoSpots">
          <p>На парковке пока нет ни одного места.</p>
        </div>
        <div v-else>
          <p>На {{ date }} свободных мест нет.</p>
          <p>Попробуйте выбрать другую дату.</p>
        </div>
      </template>

      <ul class="spot-list">
        <ParkingSpotCard v-for="spot in available" :key="spot.id" :spot="spot" @book="openForm(spot)" />
      </ul>
    </AsyncBoundary>
  </main>
</template>

<style scoped>
.container { max-width: 800px; margin: 0 auto; padding: 20px; }
.controls { margin-bottom: 20px; }
.spot-list { list-style: none; padding: 0; }
.notice { color: green; font-weight: bold; }
.error { color: red; font-weight: bold; }
</style>

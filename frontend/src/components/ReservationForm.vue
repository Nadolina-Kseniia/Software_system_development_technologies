<script setup>
import { ref, watch } from 'vue';
import { createReservation } from '@/api/reservations.js';

const props = defineProps({
  spot: { type: Object, required: true },
  date: { type: String, required: true },
});
const emit = defineEmits(['created', 'failed', 'cancel']);

const form = ref({ startsAt: '', endsAt: '' });
const fieldErrors = ref({});
const isSubmitting = ref(false);

const idempotencyKey = ref(crypto.randomUUID());
watch([form, () => props.date], () => {
  idempotencyKey.value = crypto.randomUUID();
}, { deep: true });

const toIso = (time) => new Date(`${props.date}T${time}`).toISOString();

async function submit() {
  if (isSubmitting.value) return;
  isSubmitting.value = true;
  fieldErrors.value = {};

  try {
    const reservation = await createReservation(
      {
        spotId: props.spot.id,
        startsAt: toIso(form.value.startsAt),
        endsAt: toIso(form.value.endsAt),
      },
      { idempotencyKey: idempotencyKey.value },
    );
    emit('created', reservation);
    } catch (error) {
    // Если это ошибка валидации, показываем у полей
    if (error.name === 'ValidationError') {
      fieldErrors.value = error.getFieldErrors();
    } else {
      // В остальных случаях отдаем родителю
  } catch (error) {
    // Если пришла ошибка 422 и есть массив fields — показываем у полей
    if (error.status === 422 && error.fields && error.fields.length > 0) {
      fieldErrors.value = Object.fromEntries(
        error.fields.map((item) => [item.field, item.message]),
      );
    } else {
      // В остальных случаях отдаем ошибку родителю
      emit('failed', error);
    }
  } finally {
    isSubmitting.value = false;
  }
}
</script>

<template>
  <form class="reservation-form" @submit.prevent="submit">
    <h3>Бронь места {{ spot.code }}</h3>

    <div class="field">
      <label for="starts-at">Начало</label>
      <input id="starts-at" v-model="form.startsAt" type="time" required />
      <p v-if="fieldErrors.starts_at" class="error" role="alert">{{ fieldErrors.starts_at }}</p>
    </div>

    <div class="field">
      <label for="ends-at">Окончание</label>
      <input id="ends-at" v-model="form.endsAt" type="time" required />
      <p v-if="fieldErrors.ends_at" class="error" role="alert">{{ fieldErrors.ends_at }}</p>
    </div>

    <div class="actions">
      <button type="submit" :disabled="isSubmitting">
        {{ isSubmitting ? 'Отправка...' : 'Подтвердить' }}
      </button>
      <button type="button" @click="$emit('cancel')">Отмена</button>
    </div>
  </form>
</template>

<style scoped>
.reservation-form { border: 1px solid #ccc; padding: 15px; margin-top: 15px; background: #f9f9f9; }
.field { margin-bottom: 10px; }
.error { color: red; font-size: 0.9em; margin: 5px 0 0; }
.actions { display: flex; gap: 10px; }
</style>

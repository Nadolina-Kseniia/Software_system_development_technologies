<script setup>
defineProps({
  spot: { type: Object, required: true },
});
defineEmits(['book']);
</script>

<template>
  <li class="spot-card">
    <div class="spot-info">
      <strong>{{ spot.code }}</strong>
      <span class="spot-kind">({{ spot.kind }})</span>
      <span v-if="spot.is_available" class="status available">Свободно</span>
      <span v-else class="status busy">Занято</span>
    </div>
    <button
      type="button"
      :disabled="!spot.is_available"
      @click="$emit('book', spot)"
    >
      Забронировать
    </button>
  </li>
</template>

<style scoped>
.spot-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  border: 1px solid #ccc;
  margin-bottom: 8px;
  border-radius: 4px;
}
.spot-kind { color: #666; font-size: 0.9em; margin-left: 8px; }
.status { margin-left: 10px; font-weight: bold; font-size: 0.9em; }
.available { color: green; }
.busy { color: red; }
</style>

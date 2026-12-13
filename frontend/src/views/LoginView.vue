<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth.js';

const router = useRouter();
const auth = useAuthStore();

const email = ref('');
const password = ref('');
const error = ref(null);
const isLoading = ref(false);

async function handleLogin() {
  isLoading.value = true;
  error.value = null;
  try {
    await auth.login(email.value, password.value);
    router.push('/'); // Перенаправляем на главную
  } catch (e) {
    error.value = e.userMessage || 'Ошибка входа';
  } finally {
    isLoading.value = false;
  }
}
</script>

<template>
  <main class="login-container">
    <h1>Вход в систему</h1>
    <form @submit.prevent="handleLogin" class="login-form">
      <div class="field">
        <label for="email">Электронная почта</label>
        <input id="email" v-model="email" type="email" required autocomplete="username" />
      </div>
      <div class="field">
        <label for="password">Пароль</label>
        <input id="password" v-model="password" type="password" required autocomplete="current-password" />
      </div>

      <p v-if="error" class="error" role="alert">{{ error }}</p>

      <button type="submit" :disabled="isLoading">
        {{ isLoading ? 'Вход...' : 'Войти' }}
      </button>
    </form>
  </main>
</template>

<style scoped>
.login-container { max-width: 400px; margin: 50px auto; padding: 20px; }
.login-form { display: flex; flex-direction: column; gap: 15px; }
.field { display: flex; flex-direction: column; }
.error { color: red; }
</style>

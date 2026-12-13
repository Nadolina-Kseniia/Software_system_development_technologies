<script setup>
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth.js';

const auth = useAuthStore();
const router = useRouter();

function handleLogout() {
  auth.logout();
  router.push('/');
}
</script>

<template>
  <div class="app">
    <header class="navbar">
      <div class="logo">
        <strong>Парковка</strong>
      </div>
      <nav class="nav-links">
        <router-link to="/">Свободные места</router-link>
        <router-link to="/reservations">Мои брони</router-link>

        <template v-if="auth.user">
          <span class="user-email">{{ auth.user }}</span>
          <button @click="handleLogout" class="btn-logout">Выйти</button>
        </template>
        <template v-else>
          <router-link to="/login">Войти</router-link>
        </template>
      </nav>
    </header>

    <main class="content">
      <RouterView />
    </main>
  </div>
</template>

<style>
/* Базовые стили для всего приложения */
body {
  margin: 0;
  font-family: system-ui, -apple-system, sans-serif;
  background-color: #f5f5f5;
}
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 20px;
  background: #fff;
  border-bottom: 1px solid #ddd;
}
.nav-links {
  display: flex;
  gap: 15px;
  align-items: center;
}
.nav-links a {
  text-decoration: none;
  color: #333;
}
.nav-links a.router-link-active {
  font-weight: bold;
  color: #0066cc;
}
.user-email {
  font-size: 0.9em;
  color: #666;
}
.btn-logout {
  background: none;
  border: 1px solid #ccc;
  padding: 4px 8px;
  cursor: pointer;
  border-radius: 4px;
}
</style>

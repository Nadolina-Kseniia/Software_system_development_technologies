import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/stores/auth.js';

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/parking-spots' },
    { path: '/parking-spots', component: () => import('@/views/ParkingSpotsView.vue') },
    { path: '/reservations', component: () => import('@/views/MyReservationsView.vue'), meta: { requiresAuth: true } },
    { path: '/login', component: () => import('@/views/LoginView.vue') },
  ],
});

router.beforeEach((to) => {
  const auth = useAuthStore();
  if (to.meta.requiresAuth && !auth.user) return '/login';
});

export default router;

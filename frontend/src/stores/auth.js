// src/stores/auth.js
import { defineStore } from 'pinia';
import { ref } from 'vue';
import { request } from '@/api/client.js';
import { ApiError } from '@/api/errors.js';

const REFRESH_KEY = 'parking.refresh';

/**
 * Read the subject claim from a JWT access token.
 *
 * No signature check here: the server checks it on every request.
 * The client only needs to know who is logged in to show it.
 */
function decodeSubject(token) {
  // JWT payload is the second part, base64url encoded
  const payload = token.split('.')[1].replaceAll('-', '+').replaceAll('_', '/');
  // atob decodes base64, but needs padding
  const padded = payload + '='.repeat((4 - payload.length % 4) % 4);
  return JSON.parse(atob(padded)).sub;
}

export const useAuthStore = defineStore('auth', () => {
  // Access token in memory only: localStorage is readable by any script
  // on the page, and a stolen access token is usable for 15 minutes.
  const access = ref(null);
  const user = ref(null);
  let refreshPromise = null;

  async function login(email, password) {
    const tokens = await request('/v1/auth/token', {
      method: 'POST',
      body: { email, password },
      auth: false,
      schema: 'TokenPair',
    });

    access.value = tokens.access_token;

    // Refresh token must survive a page reload, hence localStorage.
    // Trade-off recorded in ADR-0008.
    localStorage.setItem(REFRESH_KEY, tokens.refresh_token);
    user.value = decodeSubject(tokens.access_token);
  }

  async function refresh() {
    // Three requests getting 401 at once must share one refresh
    if (refreshPromise) return refreshPromise;
    refreshPromise = doRefresh().finally(() => { refreshPromise = null; });
    return refreshPromise;
  }

  async function doRefresh() {
    const stored = localStorage.getItem(REFRESH_KEY);
    if (!stored) {
      logout();
      throw new ApiError(401, { type: 'unauthorized' });
    }

    try {
      const tokens = await request('/v1/auth/refresh', {
        method: 'POST',
        body: { refresh_token: stored },
        auth: false,
        schema: 'TokenPair',
      });

      access.value = tokens.access_token;
      localStorage.setItem(REFRESH_KEY, tokens.refresh_token);

      // After a page reload this is the only place the user becomes known again
      user.value = decodeSubject(tokens.access_token);
    } catch (error) {
      // Only a rejected refresh token means "log in again". A lost connection
      // (status 0) or a 5xx says nothing about the token: keep it, let the user retry.
      if (error.status === 401 || error.status === 400) logout();
      throw error;
    }
  }

  function logout() {
    // The access token is signed and cannot be revoked (ADR-0004):
    // a stolen one remains usable until it expires. Local removal is
    // all the client can do.
    access.value = null;
    user.value = null;
    localStorage.removeItem(REFRESH_KEY);
  }

  async function accessToken() {
    if (!access.value) await refresh();
    return access.value;
  }

  return { user, login, logout, refresh, accessToken };
});

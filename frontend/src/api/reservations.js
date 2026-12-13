import { request } from './client.js';

export function createReservation({ spotId, startsAt, endsAt }, { idempotencyKey }) {
  return request('/v1/reservations', {
    method: 'POST',
    body: { spot_id: spotId, starts_at: startsAt, ends_at: endsAt },
    schema: 'Reservation',
    idempotencyKey,
  });
}

export function fetchMyReservations() {
  return request('/v1/reservations', { schema: 'ReservationListResponse' });
}

export function cancelReservation(id) {
  return request(`/v1/reservations/${id}/cancellation`, {
    method: 'POST',
    schema: 'Reservation',
  });
}

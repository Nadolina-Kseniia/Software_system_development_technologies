import { request } from './client.js';

export async function fetchParkingSpots(date) {
  // ИСКУССТВЕННАЯ ЗАДЕРЖКА ДЛЯ ПРОВЕРКИ
  await new Promise((resolve) => setTimeout(resolve, 2000));

  return request(`/v1/parking-spots?date=${encodeURIComponent(date)}`, {
    auth: false,
    schema: 'ParkingSpotListResponse',
  });
}

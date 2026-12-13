import http from 'k6/http';

export const options = {
  scenarios: {
    ramp: {
      executor: 'ramping-arrival-rate',
      startRate: 10,
      timeUnit: '1s',
      preAllocatedVUs: 50,
      stages: [
        { target: 50, duration: '30s' },  // Разгон до 50 RPS
        { target: 100, duration: '30s' }, // Разгон до 100 RPS
        { target: 200, duration: '30s' }, // Разгон до 200 RPS
      ],
    },
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8080';

export default function () {
  http.get(`${BASE_URL}/seats`);
}

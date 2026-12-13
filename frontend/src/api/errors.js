// src/api/errors.js

export const USER_MESSAGES = {
  'https://api.parking.example/problems/spot-already-reserved':
    'Это место уже занято на выбранное время. Выберите другое время или место.',
  'https://api.parking.example/problems/reservation-too-long':
    'Бронь слишком длинная. Проверьте максимальную длительность для этого типа места.',
  'https://api.parking.example/problems/outside-working-hours':
    'Выбранное время вне часов работы парковки.',
  'https://api.parking.example/problems/reservation-already-finished':
    'Бронь уже отменена или завершена.',
  'https://api.parking.example/problems/unauthorized':
    'Нужно войти заново.',
  'https://api.parking.example/problems/rate-limited':
    'Слишком много запросов. Подождите немного.',
};

export class ApiError extends Error {
  /**
   * @param {number} status  0 for a network failure or a timeout
   * @param {object} problem  RFC 9457 problem details
   */
  constructor(status, problem) {
    super(problem.title ?? `HTTP ${status}`);
    this.name = 'ApiError';
    this.status = status;
    this.type = problem.type;
    this.title = problem.title;
    this.detail = problem.detail;
    this.requestId = problem.request_id;
    this.fields = problem.errors ?? [];
  }

  /** Message fit to show a person; `detail` is for developers. */
  get userMessage() {
    return USER_MESSAGES[this.type] ?? this.title ?? 'Что-то пошло не так';
  }

  /** Retrying a 422 gives the same answer; retrying a 503 or a lost connection may not. */
  get isRetryable() {
    return this.status === 0 || this.status === 429 || this.status >= 500;
  }
}

export class ContractError extends Error {
  /**
   * @param {string} schemaName
   * @param {object[]} violations  ajv errors
   */
  constructor(schemaName, violations) {
    super(`Response does not match schema ${schemaName}`);
    this.name = 'ContractError';
    this.schemaName = schemaName;
    this.violations = violations;
  }

  get userMessage() {
    return 'Сервер прислал данные в неожиданном виде. Сообщите о проблеме администратору.';
  }

  /** A broken contract does not fix itself on retry. */
  get isRetryable() {
    return false;
  }
}
export class ValidationError extends ApiError {
  constructor(problem) {
    super(422, problem);
    this.name = 'ValidationError';
  }

  getFieldErrors() {
    return Object.fromEntries(
      (this.fields || []).map((item) => [item.field, item.message])
    );
  }
}

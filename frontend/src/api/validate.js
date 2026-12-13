// src/api/validate.js
// OpenAPI 3.1 schemas are JSON Schema 2020-12, so the 2020 build of ajv
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import { ContractError } from './errors.js';
import { schemas } from './schemas.js';

const ajv = new Ajv2020({ allErrors: true, strict: false });
addFormats(ajv);

const validators = new Map();

/**
 * Validate a server response against the schema taken from openapi.yaml.
 *
 * A mismatch is an explicit error, not something that renders as blank.
 * This is where the check that static typing would do at build time happens
 * instead: at run time, against what the server actually sent.
 *
 * @param {string} schemaName
 * @param {unknown} payload
 * @returns {unknown}
 * @throws {ContractError}
 */
export function validateResponse(schemaName, payload) {
  if (!validators.has(schemaName)) {
    const schema = schemas[schemaName];
    if (!schema) throw new Error(`Схема ${schemaName} отсутствует`);

    // '#/definitions/…' resolves against the root of the compiled schema,
    // so the root must carry the definitions, or every $ref fails to compile
    validators.set(schemaName, ajv.compile({ ...schema, definitions: schemas.definitions }));
  }

  const validate = validators.get(schemaName);
  if (!validate(payload)) {
    throw new ContractError(schemaName, validate.errors);
  }
  return payload;
}

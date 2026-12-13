// scripts/generate-schemas.js — запускается: npm run schemas
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import yaml from 'js-yaml';

// Находим корень проекта (папку frontend), так как скрипт лежит в frontend/scripts/
const __dirname = dirname(fileURLToPath(import.meta.url));
const frontendRoot = resolve(__dirname, '..');
const repoRoot = resolve(frontendRoot, '..');

const specPath = resolve(repoRoot, 'docs/api/openapi.yaml');
const spec = yaml.load(readFileSync(specPath, 'utf8'));

// Schemas from the API description are taken as they are; references
// are rewritten to local ones that ajv can resolve
const schemas = JSON.parse(
  JSON.stringify(spec.components.schemas).replaceAll(
    '#/components/schemas/', '#/definitions/',
  ),
);

// Extensible enumerations: openapi.yaml promises that a new value is added
// without a new API version, and a client meeting an unknown value must show
// the item, not fail (lab 4B). With `enum` kept, ajv would reject the whole
// list over one new kind, so the client checks these as plain strings.
// ВАЖНО: Здесь указаны ваши схемы из openapi.yaml
const EXTENSIBLE_ENUMS = ['ParkingSpotKind', 'ReservationStatus'];
for (const name of EXTENSIBLE_ENUMS) {
  if (!schemas[name]) {
    console.warn(`Предупреждение: Схема ${name} отсутствует в openapi.yaml. Пропускаем.`);
    continue;
  }
  delete schemas[name].enum;
}

const outputPath = resolve(frontendRoot, 'src/api/schemas.js');
writeFileSync(
  outputPath,
  `// ПОРОЖДЁННЫЙ ФАЙЛ. Не править руками.\n` +
  `// Источник: docs/api/openapi.yaml · Пересоздать: npm run schemas\n` +
  `export const schemas = ${JSON.stringify({ definitions: schemas, ...schemas }, null, 2)};\n`,
);

console.log(`Схемы успешно сгенерированы в ${outputPath}`);

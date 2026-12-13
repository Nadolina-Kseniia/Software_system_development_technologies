import js from '@eslint/js';
import vue from 'eslint-plugin-vue';
import prettier from 'eslint-config-prettier';
import globals from 'globals';

export default [
  // Исключения на весь проект (отдельным объектом)
  { ignores: ['dist/**', 'playwright-report/**', 'test-results/**', 'src/api/schemas.js'] },

  js.configs.recommended,
  ...vue.configs['flat/recommended'],

  // Глобальные переменные для браузера
  { files: ['src/**/*.{js,vue}'], languageOptions: { globals: globals.browser } },

  // Глобальные переменные для Node.js (конфиги, скрипты, тесты)
  {
    files: ['*.config.js', 'scripts/**/*.js', 'tests/**/*.js'],
    languageOptions: { globals: { ...globals.node, ...globals.browser } },
  },

  {
    rules: {
      'no-unused-vars': 'error',
      'no-console': ['error', { allow: ['warn', 'error'] }],
      'eqeqeq': ['error', 'always'],
      'vue/multi-word-component-names': 'error',
      'vue/no-v-html': 'error', // Защита от XSS
    },
  },

  // Отключает правила форматирования, которые конфликтуют с Prettier
  prettier,
];

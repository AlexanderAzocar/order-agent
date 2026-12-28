//  @ts-check

import { tanstackConfig } from '@tanstack/eslint-config'
import eslintConfigPrettier from 'eslint-config-prettier'

export default [
  ...tanstackConfig,
  {
    rules: {
      'import/no-cycle': 'off',
      'import/order': 'off',
      'sort-imports': 'off',
      '@typescript-eslint/require-await': 'off',
      'pnpm/json-enforce-catalog': 'off',
    },
  },
  {
    ignores: [
      'eslint.config.js',
      'src/routeTree.gen.ts',
      'src/lib/api-schema.ts',
      'src/components/ui/**',
      '.output/**',
      '.nitro/**',
      '.tanstack/**',
    ],
  },
  // Must stay last: turns off every stylistic rule Prettier already owns.
  eslintConfigPrettier,
]

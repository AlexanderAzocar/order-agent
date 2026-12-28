import { existsSync } from 'node:fs'
import { loadEnvFile } from 'node:process'

import { defineConfig, devices } from '@playwright/test'

// Only a worktree has this file, with its own ports.
if (existsSync('../../.env')) loadEnvFile('../../.env')
// The keys of a Clerk development application. In CI they come from its secrets.
if (existsSync('.env')) loadEnvFile('.env')
process.env.CLERK_PUBLISHABLE_KEY ??= process.env.VITE_CLERK_PUBLISHABLE_KEY
const {
  DB_PORT = '5434',
  E2E_API_PORT = '8211',
  E2E_WEB_PORT = '3211',
} = process.env

/**
 * A real browser against the real web, API, database and Clerk. Everything runs on
 * its own ports and database, so it works while `make dev` is up.
 */
const WEB = `http://localhost:${E2E_WEB_PORT}`
const API = `http://localhost:${E2E_API_PORT}`

export default defineConfig({
  testDir: './tests/e2e',
  // One database for the whole suite.
  workers: 1,
  // Clerk is on the internet, and a journey asks it many things.
  timeout: 60_000,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  reporter: 'list',
  use: { baseURL: WEB, trace: 'retain-on-failure' },
  projects: [
    { name: 'clerk', testMatch: 'clerk.setup.ts' },
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
      dependencies: ['clerk'],
    },
  ],
  webServer: [
    {
      cwd: '../api',
      // Starts from an empty database with only the demo admin.
      command: [
        'uv run alembic downgrade base',
        'uv run alembic upgrade head',
        'uv run python -m order_agent.seed',
        `uv run uvicorn order_agent.main:app --port ${E2E_API_PORT}`,
      ].join(' && '),
      url: `${API}/health`,
      env: {
        DATABASE_URL: `postgresql+psycopg://orders:orders@localhost:${DB_PORT}/api_e2e`,
        WEB_URL: WEB,
      },
    },
    {
      // Vite refuses a second server for the same project without the flag.
      command: `pnpm exec vite dev --port ${E2E_WEB_PORT} --bypass-lock`,
      url: `${WEB}/login`,
      env: { API_URL: API },
    },
  ],
})

import { defineConfig, devices } from '@playwright/test'

/**
 * A real browser against the real web, API and database. Everything runs on its
 * own ports and database, so it works while `make dev` is up.
 */
const WEB = 'http://localhost:3211'
const API = 'http://localhost:8211'

export default defineConfig({
  testDir: './tests/e2e',
  // One database for the whole suite.
  workers: 1,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  reporter: 'list',
  use: { baseURL: WEB, trace: 'retain-on-failure' },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: [
    {
      cwd: '../api',
      // Starts from an empty database with only the demo admin.
      command: [
        'uv run alembic downgrade base',
        'uv run alembic upgrade head',
        'uv run python -m order_agent.seed',
        'uv run uvicorn order_agent.main:app --port 8211',
      ].join(' && '),
      url: `${API}/health`,
      env: {
        DATABASE_URL:
          'postgresql+psycopg://pedidos:pedidos@localhost:5434/api_e2e',
        COOKIE_SECURE: 'false',
      },
    },
    {
      // Vite refuses a second server for the same project without the flag.
      command: 'pnpm exec vite dev --port 3211 --bypass-lock',
      url: `${WEB}/login`,
      env: { API_URL: API },
    },
  ],
})

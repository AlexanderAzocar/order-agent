import { expect, test } from '@playwright/test'

import type { Page } from '@playwright/test'

const ADMIN = { email: 'demo@example.com', password: 'order-agent-demo' }

async function signIn(
  page: Page,
  { email, password }: { email: string; password: string },
) {
  await page.goto('/login')
  await page.getByLabel('Email').fill(email)
  await page.getByLabel('Password').fill(password)
  await page.getByRole('button', { name: 'Sign in' }).click()
}

test('a visitor signs in and out', async ({ page }) => {
  await page.goto('/users')
  await expect(page).toHaveURL('/login')

  await signIn(page, { ...ADMIN, password: 'not-the-password' })
  await expect(page.getByText('Wrong email or password')).toBeVisible()

  await signIn(page, ADMIN)
  await expect(
    page.getByRole('heading', { name: 'Hello, Demo Admin' }),
  ).toBeVisible()

  await page.getByRole('button', { name: 'Demo Admin' }).click()
  await page.getByRole('menuitem', { name: 'Sign out' }).click()
  await expect(page).toHaveURL('/login')
  await page.goto('/')
  await expect(page).toHaveURL('/login')
})

test('an admin adds a reviewer and later removes their access', async ({
  page,
  browser,
}) => {
  const reviewer = { email: 'luis@example.com', password: 'a-long-password' }

  await signIn(page, ADMIN)
  await page.getByRole('link', { name: 'Users' }).click()
  await page.getByRole('button', { name: 'Add user' }).click()
  const dialog = page.getByRole('dialog')
  await dialog.getByLabel('Name').fill('Luis Vega')
  await dialog.getByLabel('Email').fill(reviewer.email)
  await dialog.getByLabel('Password').fill(reviewer.password)
  await dialog.getByRole('button', { name: 'Add user' }).click()
  await expect(page.getByRole('row', { name: /Luis Vega/ })).toBeVisible()

  const context = await browser.newContext()
  const reviewerPage = await context.newPage()
  await signIn(reviewerPage, reviewer)
  await expect(
    reviewerPage.getByRole('heading', { name: 'Hello, Luis Vega' }),
  ).toBeVisible()
  await expect(reviewerPage.getByRole('link', { name: 'Users' })).toHaveCount(0)
  await reviewerPage.goto('/users')
  await expect(reviewerPage).toHaveURL('/')

  const access = page.getByRole('switch', { name: 'Luis Vega can sign in' })
  await access.click()
  await expect(access).not.toBeChecked()
  await reviewerPage.reload()
  await expect(reviewerPage).toHaveURL('/login')
  await context.close()
})

import { clerk, setupClerkTestingToken } from '@clerk/testing/playwright'
import { expect, test } from '@playwright/test'

import { deleteAccount, findInvitationLink } from './clerk'

import type { Page } from '@playwright/test'

// The seed creates it.
const ADMIN = {
  email: 'demo+clerk_test@example.com',
  password: 'order-agent-demo',
}

/** Without the form, which the first test already covers. */
async function signIn(page: Page, emailAddress: string) {
  await page.goto('/login')
  await clerk.signIn({ page, emailAddress })
  await page.goto('/')
  // Clerk starts after React, so from here on the page answers to clicks.
  await clerk.loaded({ page })
}

test('a visitor signs in and out', async ({ page }) => {
  await setupClerkTestingToken({ page })
  await page.goto('/users')
  await expect(page).toHaveURL('/login')

  await page.getByLabel('Email address').fill(ADMIN.email)
  await page.getByRole('button', { name: 'Continue', exact: true }).click()
  await page.getByLabel('Password', { exact: true }).fill(ADMIN.password)
  await page.getByRole('button', { name: 'Continue', exact: true }).click()
  await expect(
    page.getByRole('heading', { name: 'Hello, Demo Admin' }),
  ).toBeVisible()

  await page.getByRole('button', { name: 'Demo Admin' }).click()
  await page.getByRole('menuitem', { name: 'Sign out' }).click()
  await expect(page).toHaveURL('/login')
  await page.goto('/')
  await expect(page).toHaveURL('/login')
})

test('an admin invites a reviewer and later removes their access', async ({
  page,
  browser,
}) => {
  // Its own address, so several runs can share the Clerk application.
  const reviewer = `luis.${Date.now()}+clerk_test@example.com`

  await signIn(page, ADMIN.email)
  await page.getByRole('link', { name: 'Users' }).click()
  await page.getByRole('button', { name: 'Invite user' }).click()
  const dialog = page.getByRole('dialog')
  await dialog.getByLabel('Name').fill('Luis Vega')
  await dialog.getByLabel('Email').fill(reviewer)
  await dialog.getByRole('button', { name: 'Invite user' }).click()
  await expect(page.getByRole('row', { name: /Luis Vega/ })).toBeVisible()

  const context = await browser.newContext()
  try {
    const reviewerPage = await context.newPage()
    await setupClerkTestingToken({ page: reviewerPage })
    await reviewerPage.goto(await findInvitationLink(reviewer))
    await expect(reviewerPage).toHaveURL(/\/join/)
    await reviewerPage
      .getByLabel('Password', { exact: true })
      .fill('a-long-password-for-luis')
    await reviewerPage
      .getByRole('button', { name: 'Continue', exact: true })
      .click()
    await expect(
      reviewerPage.getByRole('heading', { name: 'Hello, Luis Vega' }),
    ).toBeVisible()
    await expect(reviewerPage.getByRole('link', { name: 'Users' })).toHaveCount(
      0,
    )
    await reviewerPage.goto('/users')
    await expect(reviewerPage).toHaveURL('/')

    const access = page.getByRole('switch', { name: 'Luis Vega can sign in' })
    await access.click()
    await expect(access).not.toBeChecked()
    await reviewerPage.reload()
    await expect(reviewerPage).toHaveURL('/no-access')
  } finally {
    await context.close()
    await deleteAccount(reviewer)
  }
})

import { clerkSetup } from '@clerk/testing/playwright'
import { test as setup } from '@playwright/test'

setup('Clerk accepts an automated browser', async () => {
  await clerkSetup()
})

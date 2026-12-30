import { z } from 'astro/zod'

import data from '@/data/weeks.json'

import type { Locale } from '@/lib/copy'

const count = z.number().int().nonnegative()

/** A wrong number stops the build instead of reaching the page. */
const Week = z
  .strictObject({
    start: z.iso.date(),
    sessions: count.positive(),
    messages: count.positive(),
    cost_usd: z.number().nonnegative(),
    tools: count,
    failed_tools: count,
    skills: z.array(
      z.strictObject({
        name: z.string(),
        sessions: count,
        cost_usd: z.number().nonnegative(),
      }),
    ),
    changes: z.array(
      z.strictObject({
        commit: z.string().regex(/^[0-9a-f]{7,40}$/),
        subject: z.string(),
      }),
    ),
    /** The changes in one sentence. The author writes it. */
    summary: z
      .strictObject({ en: z.string().min(1), es: z.string().min(1) })
      .optional(),
  })
  .refine((week) => week.failed_tools <= week.tools, {
    message: 'More tools failed than were used',
  })
  .refine((week) => week.summary || week.changes.length === 0, {
    message: 'Say what changed in summary.en and summary.es',
  })

export type Week = z.infer<typeof Week>

/** From the oldest to the newest. */
export const readWeeks = (value: unknown) =>
  z
    .array(Week)
    .parse(value)
    .sort((a, b) => a.start.localeCompare(b.start))

export const weeks = readWeeks(data)

export const messageCost = (week: Week) => week.cost_usd / week.messages
export const failureRate = (week: Week) =>
  week.tools ? week.failed_tools / week.tools : 0

const dates = { en: 'en-GB', es: 'es' }
const numbers = { en: 'en-US', es: 'es-MX' }

export const usd = (value: number, locale: Locale) =>
  value.toLocaleString(numbers[locale], { style: 'currency', currency: 'USD' })

export const percent = (value: number, locale: Locale) =>
  value.toLocaleString(numbers[locale], {
    style: 'percent',
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  })

export const day = (
  date: string,
  locale: Locale,
  month: 'short' | 'long' = 'long',
) =>
  new Date(date).toLocaleDateString(dates[locale], {
    day: 'numeric',
    month,
    year: month === 'long' ? 'numeric' : undefined,
    timeZone: 'UTC',
  })

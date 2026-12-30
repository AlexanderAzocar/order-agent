import { expect, test } from 'bun:test'

import { copy, locales } from '@/lib/copy'
import { agent, numbers, steps } from '@/lib/steps'
import {
  day,
  failureRate,
  messageCost,
  percent,
  readWeeks,
  usd,
} from '@/lib/weeks'

const week = {
  start: '2027-01-04',
  sessions: 3,
  messages: 8,
  cost_usd: 2,
  tools: 40,
  failed_tools: 2,
  skills: [{ name: 'open-pr', sessions: 1, cost_usd: 0.5 }],
  changes: [{ commit: '79e3bae', subject: 'docs: shorten the skills' }],
  summary: { en: 'Shorter guides.', es: 'Guías más cortas.' },
}

test('the weeks are read from the oldest to the newest', () => {
  const later = { ...week, start: '2027-01-11' }

  const weeks = readWeeks([later, week])

  expect(weeks.map(({ start }) => start)).toEqual(['2027-01-04', '2027-01-11'])
})

test.each([
  ['more tools failed than were used', { failed_tools: 41 }],
  ['no messages', { messages: 0 }],
  ['a date that does not exist', { start: '2027-02-30' }],
  ['a commit that would change the link', { commit: '../../x' }],
  ['changes that nobody explained', { summary: undefined }],
  ['a field nobody expects, such as an email', { email: 'ana@example.com' }],
])('a week with %s is refused', (_, change) => {
  const wrong =
    'commit' in change
      ? { ...week, changes: [{ ...change, subject: 'x' }] }
      : { ...week, ...change }

  expect(() => readWeeks([wrong])).toThrow()
})

test('the averages of a week', () => {
  expect(messageCost(week)).toBe(0.25)
  expect(failureRate(week)).toBe(0.05)
  expect(failureRate({ ...week, tools: 0, failed_tools: 0 })).toBe(0)
})

test('numbers and dates are written as each language does', () => {
  expect(day('2027-01-04', 'en')).toBe('4 January 2027')
  expect(day('2027-01-04', 'es')).toBe('4 de enero de 2027')
  expect([usd(0.48, 'en'), usd(0.48, 'es')]).toEqual(['$0.48', 'USD\u00a00.48'])
  expect([percent(0.061, 'en'), percent(0.05, 'es')]).toEqual(['6.1%', '5.0%'])
})

test.each([...locales])(
  'every link of a step has its words in %s',
  (locale) => {
    for (const { id, links } of [...steps, numbers, agent])
      expect(copy[locale].steps[id].links).toHaveLength(links.length)
  },
)

import { REPO } from '@/lib/links'

import type { quotes } from '@/lib/links'

export type StepId = 'checks' | 'worktrees' | 'skills' | 'numbers' | 'agent'

export interface Step {
  id: StepId
  tone: string
  /** Its name in the index, the same in both languages. */
  short?: string
  /** Without a date, it is not done yet. */
  date?: string
  /** Their words are in copy.ts, in the same order. */
  links: string[]
  quote?: keyof typeof quotes
  faults?: { of: number; caught: [number, number] }
}

/** What is the same in every language. The texts are in copy.ts. */
export const steps: Step[] = [
  {
    id: 'checks',
    short: 'CI',
    date: '2026-12-27',
    tone: 'text-violet',
    links: [
      `${REPO}/blob/main/.github/workflows/ci.yml`,
      `${REPO}/rules/30672775`,
    ],
  },
  {
    id: 'worktrees',
    short: 'Worktrees',
    date: '2026-12-28',
    tone: 'text-emerald',
    links: [
      `${REPO}/pull/6`,
      `${REPO}/blob/main/.agents/skills/delegate-task/SKILL.md`,
    ],
  },
  {
    id: 'skills',
    short: 'Evals',
    date: '2026-12-29',
    tone: 'text-tomato',
    links: [`${REPO}/pull/8`, `${REPO}/pull/9`],
    quote: 'evaluate',
    faults: { of: 8, caught: [8, 7] },
  },
]

/** Only until there is a week with numbers. */
export const numbers: Step = { id: 'numbers', tone: 'text-soft', links: [] }

export const agent: Step = { id: 'agent', tone: 'text-soft', links: [] }

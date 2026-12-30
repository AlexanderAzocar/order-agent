---
name: Order Agent, the public page
description: A transit map of how the harness of its coding agents improves.
colors:
  ground: 'light-dark(oklch(0.965 0.006 255), oklch(0.18 0.02 265))'
  ink: 'light-dark(oklch(0.18 0.015 265), oklch(0.96 0.005 255))'
  soft: 'light-dark(oklch(0.44 0.02 265), oklch(0.76 0.015 255))'
  hairline: 'light-dark(oklch(0.86 0.012 260), oklch(0.34 0.02 265))'
  cobalt: 'light-dark(oklch(0.49 0.26 264), oklch(0.68 0.17 262))'
  tomato: 'light-dark(oklch(0.62 0.22 28), oklch(0.71 0.18 28))'
  emerald: 'light-dark(oklch(0.58 0.15 152), oklch(0.75 0.16 152))'
  violet: 'light-dark(oklch(0.53 0.25 298), oklch(0.72 0.17 300))'
typography:
  display:
    fontFamily: 'Red Hat Display, system-ui, sans-serif'
    fontSize: 'clamp(2.25rem, 5.4vw, 4.75rem)'
    fontWeight: 800
    lineHeight: 1.04
    letterSpacing: '-0.03em'
  headline:
    fontFamily: 'Red Hat Display, system-ui, sans-serif'
    fontSize: '2.25rem'
    fontWeight: 800
  title:
    fontFamily: 'Red Hat Display, system-ui, sans-serif'
    fontSize: '1.875rem'
    fontWeight: 700
  body:
    fontFamily: 'Red Hat Text, system-ui, sans-serif'
    fontSize: '1rem'
    fontWeight: 400
    lineHeight: 1.5
components:
  button-primary:
    backgroundColor: '{colors.cobalt}'
    textColor: '{colors.ground}'
    rounded: '6px'
    padding: '14px 24px'
  button-primary-hover:
    backgroundColor: '{colors.ink}'
    textColor: '{colors.ground}'
---

# Design System: the public page

It only covers `apps/site`. `apps/web` keeps its own look, from shadcn. The tokens and the
drawing of the lines are in [`global.css`](src/styles/global.css).

## Overview

**Creative North Star: "The transit map"**

The page draws the history of the harness as a map. The straight line is `main`. Each
improvement is a lane that leaves it after the one before, as a branch does, and joins it
again at a station, next to its date, its text and its proof. The main line goes on, and
every week is one more station on it. At the end it turns, goes under the author's name and
leaves the screen: the work goes on. Time goes down: what is not done yet comes last, and
has no lane. Only the closed list of earlier weeks goes back, from the newest.

The main line comes in from the right, goes down next to the introduction through the three
improvements, and turns to the story. It is the mirror of the end, and an index: each name
goes to its step. A phone has no room for it, and starts with the text.

The lines are the only decoration. Everything else is calm: one ground, large headings,
plain text. Until there is a week with numbers, they are one more step of what comes next:
an empty section never gets a large heading.

## Colors

- **Cobalt:** the main line, the weekly numbers, the button and what is under a link.
- **Violet, emerald, tomato:** one lane each. They have no other meaning.
- **Soft:** dates, limits and sources, and the station of what is not done yet.
- **Ink:** text, the first station and the comparison.
- **Hairline:** the edge of the language switch.

**The Lane Rule.** Colour says which line something belongs to, never if it is good or bad.
A number that got worse looks the same as one that got better.

## Typography

Red Hat Display for headings and large numbers, Red Hat Text for the rest. Both are served
from the page itself. Text stays under 80 characters a line: at most `50ch` in this font.
Numbers that are compared use `tabular-nums`.

## Layout

Three columns, in the `track` utility: the lane, the main line and the text. From 1024px the
lane takes 128px, and the date of each week goes in its place further down. Below that it
shrinks to 17px, the weeks use the whole width, and the main line ends at the last finished
step. The introduction always uses the whole width, with the entry
of the main line at its right. From 1280px a comparison goes beside its
text.

## Elevation & Depth

Flat. No shadows, no cards: space and the line separate things.

## Shapes

Lines are 8px thick, 4px on a phone, with wide round bends. The station of something done
is always filled, and only the one of what comes next is a ring. Bars and buttons have
small corners.

## Components

- **Header:** the author's name, role and LinkedIn, before anything about the app.
- **Entry** (`Entry`): the start of the main line, from 1024px. Its stations have the colours
  that their lanes have further down. It draws itself once, in less than a second.
- **Lane** (`lane`): goes from the station before to its own. It grows with the text, so it
  needs no numbers when a text changes.
- **Station** (`station`): its centre is level with the middle of the title beside it.
- **Train** (`ride` and `train`): goes along its lane while the page moves. The station
  grows for a moment (`pulse`) when it arrives. Not on a phone, where the lane is too thin.
- **Comparison** (`Faults`): right after the text it proves. One box for each planted fault,
  filled if it was caught, with the count in text. Draw only a difference: two equal bars
  say nothing, so the 34 faults that both versions caught are a sentence.
- **Bars** (`Bars`): what each number means, and at most the last twelve weeks, with each
  value in text. A small square marks each week in which the harness changed.
- **Week** (`WeekStop`): the newest one says what changed and which skills were used. Its
  two numbers are already the last bars. The rest go after it, in a closed list.
- **Signature** (`Signature`): the end of the page. Only "Powered by" and the author's name,
  in one large sentence, with the main line under it. On a phone the line crosses the
  whole screen, without a train, because the main line ended before.
- **Language switch** (`Languages`): two links. The current one is filled with ink.

## Do's and Don'ts

### Do:

- **Do** put the proof next to each claim, as a link with its own words.
- **Do** write every text in [`copy.ts`](src/lib/copy.ts), in both languages.
- **Do** keep the page complete without motion. It only adds to it, and each one explains
  something: a line that grows, a train that arrives, a result that is counted.
- **Do** tie the map to the scroll, and end any other motion in less than a second. A number
  is never tied to the scroll: someone could stop at half of it. Nothing loops.
- **Do** put `solid` on a background that says something, so it stays in print and in high
  contrast.

### Don't:

- **Don't** add JavaScript for something CSS can do.
- **Don't** add another colour, card, shadow or gradient.

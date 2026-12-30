import type { quotes } from '@/lib/links'
import type { StepId } from '@/lib/steps'

export const locales = ['en', 'es'] as const
export type Locale = (typeof locales)[number]

interface Story {
  /** In the place of the date, for what is not done yet. */
  when?: string
  title: string
  body: string
  /** What changed after it. */
  later?: string
  /** One for each link of steps.ts, in the same order. */
  links: string[]
  /** The two versions compared, in the order of steps.ts. */
  versions?: [string, string]
  limit?: string
}

interface Copy {
  name: string
  title: string
  description: string
  author: string
  role: string
  powered: string
  contact: string
  quotes: Record<keyof typeof quotes, string>
  /** What goes after the title of a quote. */
  translated: string
  heading: string
  intro: string
  code: string
  toEvals: string
  toWeeks: string
  storyHeading: string
  storyKey: string
  /** What the drawing means. */
  mapKey: string
  caught: string
  outOf: (caught: number, of: number) => string
  steps: Record<StepId, Story>
  weeksHeading: string
  weeksIntro: string
  lower: string
  /** The key of the mark that some weeks have in the charts. */
  changed: string
  earlier: string
  /** Before the date. */
  weekOf: string
  cost: string
  costAbout: string
  failures: string
  failuresAbout: string
  averages: (cost: string, failures: string) => string
  totals: (sessions: number, messages: number, cost: string) => string
  changes: string
  noChanges: string
  skills: string
  noSkills: string
  uses: (count: number) => string
}

export const copy: Record<Locale, Copy> = {
  en: {
    name: 'English',
    title: 'Alexander Azocar: I direct AI agents, and improve how they work',
    description:
      'How the harness of the coding agents that build Order Agent improves: skills tested with evals, isolated worktrees, CI, and OpenTelemetry to measure the work.',
    author: 'Alexander Azocar',
    role: 'AI Engineer',
    powered: 'Powered by',
    contact: 'Contact me on LinkedIn',
    quotes: {
      steer: '“Humans steer. Agents execute.”',
      evaluate:
        '“When we evaluate ‘an agent,’ we’re evaluating the harness and the model working together.”',
    },
    translated: '',
    heading: 'I direct AI agents, and improve how they work',
    intro:
      'I define the architecture and the rules, test the agents’ skills with evals, and now use OpenTelemetry to measure what each prompt costs. Coding agents such as Claude Code and Codex build all of Order Agent: an app in FastAPI, React and Postgres that will turn free-text orders into sales orders in an ERP.',
    code: 'See the code on GitHub',
    toEvals: 'See the eval results',
    toWeeks: 'Go to the weekly numbers',
    storyHeading: 'How the harness evolves',
    storyKey:
      'The harness is everything around the model: AGENTS.md, skills, tests, CI and worktrees. Each project needs its own.',
    mapKey:
      'The long blue line is the main branch. Each line that leaves it is an improvement, merged on the date beside it.',
    caught: 'Injected faults each agent caught with its own tests',
    outOf: (caught, of) => `${caught} of ${of}`,
    steps: {
      checks: {
        title: 'CI on every pull request',
        body: 'Agents write the code, so a pull request only reaches main if lint, types, tests and the Docker image builds pass. All except those from Dependabot and forks also run the e2e tests with Playwright. Nobody can bypass these checks, not even me.',
        links: ['CI workflow', 'Ruleset for main'],
      },
      worktrees: {
        title: 'Parallel agents in worktrees',
        body: 'Each agent has its own copy of the repository, its own Postgres and its own ports, so several can work at once. A second one, with a clean context, reviews the diff: the first time, Codex made the change and Claude Code reviewed it.',
        links: [
          'PR #6: worktrees and hexagonal architecture',
          'Skill to delegate a task',
        ],
      },
      skills: {
        title: 'Skills tested with evals',
        body: 'A skill is a guide the agent loads for one kind of task. I tested the six for the API and its tests: two agents did the same task, one with them and one without, and the same eight faults were injected into the code of both.',
        later:
          'Then I cut the skills by 40%, because they repeated the code and AGENTS.md. In three tasks, the agents’ own tests caught all 34 injected faults with each version: the short one did no worse, but it is not proven better.',
        links: [
          'PR #8: the skills and their eval',
          'PR #9: the short version and its eval',
        ],
        versions: ['Agent with skills', 'Agent without skills'],
        limit:
          'One run of each: a hint, not proof. The tasks and the script are not public.',
      },
      numbers: {
        when: 'Next',
        title: 'Cost and errors, week by week',
        body: 'Since 29 December 2026, OpenTelemetry has been recording what each prompt costs and how many tool calls end in an error. The first week ends on 3 January 2027, and its numbers will be here.',
        links: [],
      },
      agent: {
        when: 'Later',
        title: 'The agent that reads the orders',
        body: 'It is not built yet: so far the app has sign-in, invitations and roles. Langfuse will trace each call to the model.',
        links: [],
      },
    },
    weeksHeading: 'Week by week',
    weeksIntro:
      'Since 29 December 2026 I have been measuring with OpenTelemetry what each prompt costs and how many tool calls end in an error.',
    lower: 'Easier tasks alone can lower both numbers.',
    changed: 'The harness changed that week.',
    earlier: 'Earlier weeks',
    weekOf: 'Week of',
    cost: 'Cost per prompt',
    costAbout: 'An estimate, at the prices of the Claude API.',
    failures: 'Tool error rate',
    failuresAbout: 'Out of all the tool calls.',
    averages: (cost, failures) =>
      `${cost} per prompt, and ${failures} of the tool calls ended in an error.`,
    totals: (sessions, messages, cost) =>
      `${sessions} ${sessions === 1 ? 'session' : 'sessions'}, ${messages} ${messages === 1 ? 'prompt' : 'prompts'}, ${cost} in total.`,
    changes: 'What changed in the harness',
    noChanges: 'Nothing in the instructions, the skills or the Makefile.',
    skills: 'Skills of the repository used that week',
    noSkills: 'None.',
    uses: (count) => `${count} ${count === 1 ? 'session' : 'sessions'}`,
  },
  es: {
    name: 'Español',
    title: 'Alexander Azocar: dirijo agentes de IA y mejoro cómo trabajan',
    description:
      'Cómo mejora el harness de los agentes que construyen Order Agent: skills probadas con evals, worktrees aislados, CI, y OpenTelemetry para medir el trabajo.',
    author: 'Alexander Azocar',
    role: 'AI Engineer',
    powered: 'Impulsado por',
    contact: 'Escríbeme por LinkedIn',
    quotes: {
      steer: '«Las personas dirigen. Los agentes ejecutan.»',
      evaluate:
        '«Cuando evaluamos “un agente”, evaluamos el harness y el modelo trabajando juntos.»',
    },
    translated: ' (traducido del inglés)',
    heading: 'Dirijo agentes de IA y mejoro cómo trabajan',
    intro:
      'Defino la arquitectura y las reglas, pruebo con evals las skills de los agentes y ahora mido con OpenTelemetry cuánto cuesta cada prompt. Agentes de programación como Claude Code y Codex construyen todo Order Agent: una app en FastAPI, React y Postgres que convertirá pedidos en texto libre en órdenes de venta de un ERP.',
    code: 'Ver el código en GitHub',
    toEvals: 'Ver los resultados de las evals',
    toWeeks: 'Ir a los números de cada semana',
    storyHeading: 'Cómo evoluciona el harness',
    storyKey:
      'El harness es todo lo que rodea al modelo: AGENTS.md, skills, tests, CI y worktrees. Cada proyecto necesita el suyo.',
    mapKey:
      'La línea azul larga es la rama main. Cada línea que sale de ella es una mejora, integrada en la fecha que tiene al lado.',
    caught: 'Fallos inyectados que detectó cada agente con sus tests',
    outOf: (caught, of) => `${caught} de ${of}`,
    steps: {
      checks: {
        title: 'CI en cada pull request',
        body: 'El código lo escriben agentes, así que un pull request solo entra a main si pasan lint, tipos, tests y la construcción de las imágenes de Docker. En todos, salvo los de Dependabot y los forks, se ejecutan también los tests e2e con Playwright. Nadie puede saltarse estos controles, ni siquiera yo.',
        links: ['Workflow de CI', 'Ruleset de main'],
      },
      worktrees: {
        title: 'Agentes en paralelo con worktrees',
        body: 'Cada agente tiene su copia del repositorio, su Postgres y sus puertos, así que varios pueden trabajar a la vez. Otro, con el contexto limpio, revisa el diff: la primera vez, Codex hizo el cambio y Claude Code lo revisó.',
        links: [
          'PR #6: worktrees y arquitectura hexagonal',
          'Skill para delegar una tarea',
        ],
      },
      skills: {
        title: 'Skills probadas con evals',
        body: 'Una skill es una guía que el agente carga para un tipo de tarea. Probé las seis de la API y sus tests: dos agentes hicieron la misma tarea, uno con ellas y otro sin ellas, y se inyectaron los mismos ocho fallos en el código de los dos.',
        later:
          'Después acorté las skills un 40%, porque repetían el código y AGENTS.md. En tres tareas, los tests de los agentes detectaron los 34 fallos inyectados con cada versión: la corta no salió peor, pero no está demostrado que sea mejor.',
        links: [
          'PR #8: las skills y su eval',
          'PR #9: la versión corta y su eval',
        ],
        versions: ['Agente con skills', 'Agente sin skills'],
        limit:
          'Una ejecución de cada uno: es un indicio, no una demostración. Las tareas y el script no son públicos.',
      },
      numbers: {
        when: 'Lo que sigue',
        title: 'Costo y errores, semana a semana',
        body: 'Desde el 29 de diciembre de 2026, OpenTelemetry registra cuánto cuesta cada prompt y cuántas llamadas a herramientas dan error. La primera semana termina el 3 de enero de 2027, y sus números estarán aquí.',
        links: [],
      },
      agent: {
        when: 'Después',
        title: 'El agente que lee los pedidos',
        body: 'Todavía no está hecho: por ahora la app tiene inicio de sesión, invitaciones y roles. Langfuse registrará la traza de cada llamada al modelo.',
        links: [],
      },
    },
    weeksHeading: 'Semana a semana',
    weeksIntro:
      'Desde el 29 de diciembre de 2026 mido con OpenTelemetry cuánto cuesta cada prompt y cuántas llamadas a herramientas dan error.',
    lower: 'Con tareas más fáciles, los dos números también pueden bajar.',
    changed: 'El harness cambió esa semana.',
    earlier: 'Semanas anteriores',
    weekOf: 'Semana del',
    cost: 'Costo por prompt',
    costAbout: 'Una estimación, con los precios de la API de Claude.',
    failures: 'Tasa de errores de herramientas',
    failuresAbout: 'Sobre todas las llamadas a herramientas.',
    averages: (cost, failures) =>
      `${cost} por prompt, y el ${failures} de las llamadas a herramientas terminó en error.`,
    totals: (sessions, messages, cost) =>
      `${sessions} ${sessions === 1 ? 'sesión' : 'sesiones'}, ${messages} ${messages === 1 ? 'prompt' : 'prompts'}, ${cost} en total.`,
    changes: 'Qué cambió en el harness',
    noChanges: 'Nada en las instrucciones, las skills ni el Makefile.',
    skills: 'Skills del repositorio usadas esa semana',
    noSkills: 'Ninguna.',
    uses: (count) => `${count} ${count === 1 ? 'sesión' : 'sesiones'}`,
  },
}

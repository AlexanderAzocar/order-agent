import tailwindcss from '@tailwindcss/vite'
import { defineConfig, fontProviders } from 'astro/config'

export default defineConfig({
  site: 'https://alexanderazocar.github.io',
  base: '/order-agent',
  i18n: { locales: ['en', 'es'], defaultLocale: 'en' },
  fonts: [
    {
      provider: fontProviders.local(),
      name: 'Red Hat Display',
      cssVariable: '--red-hat-display',
      fallbacks: ['system-ui', 'sans-serif'],
      options: {
        variants: [
          {
            weight: '300 900',
            style: 'normal',
            src: [
              '@fontsource-variable/red-hat-display/files/red-hat-display-latin-wght-normal.woff2',
            ],
          },
        ],
      },
    },
    {
      provider: fontProviders.local(),
      name: 'Red Hat Text',
      cssVariable: '--red-hat-text',
      fallbacks: ['system-ui', 'sans-serif'],
      options: {
        variants: [
          {
            weight: '300 700',
            style: 'normal',
            src: [
              '@fontsource-variable/red-hat-text/files/red-hat-text-latin-wght-normal.woff2',
            ],
          },
        ],
      },
    },
  ],
  vite: { plugins: [tailwindcss()] },
})

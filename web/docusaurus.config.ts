import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';
import benchDataPlugin from './plugins/bench-data';

// The site shows experiments/ as before/after comparisons. The pages under
// /experiments/<id> come from plugins/bench-data.ts; the method and how-to pages
// come from ../docs.
// Docusaurus builds one locale at a time and names it here.
const KO = process.env.DOCUSAURUS_CURRENT_LOCALE === 'ko';

const config: Config = {
  title: 'DFIR MCP Bench',
  tagline: 'Before/after evidence for DFIR MCP server changes',
  favicon: 'img/custom_logo.png',
  // CSS cascade layers off: the build polyfills them by adding :not(#\#)
  // to Infima's selectors, which then outrank the site's own table styles.
  future: {
    v4: {
      removeLegacyPostBuildHeadAttribute: true,
      useCssCascadeLayers: false,
      siteStorageNamespacing: true,
      fasterByDefault: true,
      mdx1CompatDisabledByDefault: true,
    },
  },

  url: 'https://trace2bac.github.io',
  // `npm start` serves at /, build and serve use the GitHub Pages path. BASE_URL overrides both.
  baseUrl: process.env.BASE_URL ?? (process.argv.includes('start') ? '/' : '/dfir-mcp-bench/'),
  organizationName: 'Trace2Bac',
  projectName: 'dfir-mcp-bench',

  onBrokenLinks: 'throw',
  // Run pages link each run to its files in the repository.
  customFields: {repoTree: 'https://github.com/Trace2Bac/dfir-mcp-bench/tree/main'},
  // English is the default; Korean is served under /ko/. Experiment and case
  // text uses `<field>_ko` from the YAML files on the Korean site (see plugins/bench-data.ts).
  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'ko'],
    localeConfigs: {en: {label: 'English'}, ko: {label: '한국어'}},
  },

  presets: [
    [
      'classic',
      {
        // Dated write-ups across experiments (docs/), next to the experiment pages.
        docs: {
          // docs/ko/ holds the Korean version of each document under the same
          // name, and the Korean site is built from it.
          path: KO ? '../docs/ko' : '../docs',
          routeBasePath: 'docs',
          exclude: ['ko/**', '**/_*.{js,jsx,ts,tsx,md,mdx}', '**/_*/**', '**/*.test.{js,jsx,ts,tsx}', '**/__tests__/**'],
          sidebarPath: undefined,
        },
        blog: false,
        theme: {customCss: './src/css/custom.css'},
      } satisfies Preset.Options,
    ],
  ],

  plugins: [benchDataPlugin],

  // Local search, built into the site at build time (no external service).
  themes: [
    [
      '@easyops-cn/docusaurus-search-local',
      {
        hashed: true,
        language: ['en', 'ko'],
        docsRouteBasePath: 'docs',
        indexBlog: false,
        indexPages: true,
        highlightSearchTermsOnTargetPage: true,
      },
    ],
  ],

  themeConfig: {
    colorMode: {respectPrefersColorScheme: true},
    image: 'img/custom_logo.png',
    navbar: {
      title: 'DFIR MCP Bench',
      logo: {alt: 'Trace2Bac logo', src: 'img/custom_logo.png'},
      items: [
        // Verification is the home page; the few scenario cases are reached from there.
        {to: '/', label: 'Verification', position: 'left', activeBaseRegex: '^/(experiments/.*|cases(/.*)?)?$'},
        // The matrix's problems and what the bench has on each (src/pages/problems.tsx).
        {to: '/problems', label: 'Problems', position: 'left'},
        {to: '/pocs', label: 'PoCs', position: 'left'},
        {to: '/patches', label: 'Patches', position: 'left'},
        {type: 'localeDropdown', position: 'right'},
        {href: 'https://github.com/Trace2Bac/dfir-mcp-bench', label: 'GitHub', position: 'right'},
      ],
    },
    footer: {
      style: 'light',
      // The documents (docs/) are few; they are linked here instead of the navbar.
      links: [
        {label: 'Review method', to: '/docs/review-method'},
        {label: 'DFIR MCP Matrix', href: 'https://trace2bac.github.io/dfir-mcp-matrix/'},
      ],
      copyright: 'Copyright © 2026 Trace2Bac. Built with Docusaurus.',
    },
    prism: {theme: prismThemes.github, darkTheme: prismThemes.dracula},
  } satisfies Preset.ThemeConfig,
};

export default config;

import { defineConfig } from 'astro/config';

export default defineConfig({
  // absolute URLs for canonical, hreflang alternates and Open Graph
  site: 'https://deskmate.devspace.pp.ua',
  // a CSP meta tag on every page with hashes of the scripts and styles Astro emits;
  // nginx adds the directives a meta tag cannot carry (frame-ancestors)
  security: {
    csp: {
      directives: ["default-src 'self'", "img-src 'self' data:", "connect-src 'self'", "object-src 'none'", "base-uri 'self'"],
    },
  },
  // no Markdown code blocks on the site, and Shiki colours tokens with inline styles the CSP would block
  markdown: { syntaxHighlight: false },
  i18n: {
    locales: ['en', 'uk'],
    defaultLocale: 'en',
  },
  vite: {
    // make api serves FastAPI on 8051; in production nginx routes /api the same way
    server: { proxy: { '/api': 'http://127.0.0.1:8051' } },
  },
});

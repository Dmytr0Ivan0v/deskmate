import { resolve } from 'node:path';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { defineConfig } from 'vite';

// Two pages of one product: the Mini App the student opens from the bot and the teacher's dashboard.
// They share the style and the API client; nginx serves them at /mini/ and /dashboard/ next to the site.
export default defineConfig({
  plugins: [svelte()],
  input: {
    mini: resolve(import.meta.dirname, 'mini/index.html'),
    dashboard: resolve(import.meta.dirname, 'dashboard/index.html'),
  },
  build: {
    // no inline scripts or data: URLs, so the CSP needs no hashes for them
    assetsInlineLimit: 0,
  },
  // make api serves FastAPI on 8051; in production nginx routes /api the same way
  server: { proxy: { '/api': 'http://127.0.0.1:8051' } },
});

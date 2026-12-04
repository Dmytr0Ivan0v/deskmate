// Where the apps live: in production nginx serves them on this origin, in development Vite on its own port.
// localhost on both sides, so the browser sends the app's cookie inside the frame.
const ORIGIN = import.meta.env.DEV ? 'http://localhost:4325' : '';

export function miniUrl(slug: string, lang: string): string {
  return `${ORIGIN}/mini/?school=${slug}&lang=${lang}`;
}

export function dashboardUrl(lang: string): string {
  return `${ORIGIN}/dashboard/?lang=${lang}`;
}

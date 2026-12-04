// The two schools of the demo, as api/config.yaml has them, with the username of each school's bot.
export interface School {
  slug: 'maple' | 'harbor';
  name: string;
  bot: string; // Telegram username, without @
  accent: string; // the school's colour in its apps
}

export const SCHOOLS: School[] = [
  { slug: 'maple', name: 'Maple English School', bot: 'maple_school_bot', accent: '#c2410c' },
  { slug: 'harbor', name: 'Harbor Language Studio', bot: 'harbor_school_bot', accent: '#0f766e' },
];

export function botUrl(school: School): string {
  return `https://t.me/${school.bot}`;
}

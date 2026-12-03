// Inside Telegram the page opens with the launch data in its hash; tgWebAppData is the signed initData
// the API checks with the school's bot token. Outside Telegram it is empty and nothing here runs.

interface WebApp {
  ready(): void;
  expand(): void;
  setHeaderColor(color: string): void;
  setBackgroundColor(color: string): void;
}

declare global {
  interface Window {
    Telegram?: { WebApp: WebApp };
  }
}

export const initData = new URLSearchParams(location.hash.slice(1)).get('tgWebAppData') ?? '';

// language_code of the Telegram app: 'uk', 'en', null outside Telegram
export function telegramLang(): string | null {
  const user = new URLSearchParams(initData).get('user');
  return user ? ((JSON.parse(user) as { language_code?: string }).language_code ?? null) : null;
}

// the official script: it shows the app, and sets --tg-theme-* that product.css switches to
export function startTelegram(): void {
  if (!initData) return;
  document.documentElement.classList.add('telegram');
  const script = document.createElement('script');
  script.src = 'https://telegram.org/js/telegram-web-app.js';
  script.onload = () => {
    const app = window.Telegram?.WebApp;
    if (!app) return;
    app.ready();
    app.expand();
    app.setHeaderColor('secondary_bg_color');
    app.setBackgroundColor('secondary_bg_color');
  };
  document.head.append(script);
}

export const en = {
  lang: 'en',
  langName: 'English',
  langShort: 'en',
  site: {
    title: 'Deskmate',
    description:
      'Deskmate: a demo of the Telegram bot platform Dmytro Ivanov, Python Backend Developer, built for language schools. Two schools, a bot each, one server.',
    portfolio: 'Portfolio',
    themeLight: 'Light theme',
  },
  nav: {
    try: 'Try it',
    how: 'How it works',
    source: 'Source',
  },
  hero: {
    kicker: 'Telegram bots for language schools',
    lead: 'A demo of the platform I built for language schools. Two made-up schools, each with its own Telegram bot, on one server. The code of the original is closed; this one is open.',
  },
  schools: {
    eyebrow: 'two schools, one server',
    title: 'try it',
    text: 'Each school has its own Telegram bot. Scan a code with your phone, or open the same app in this browser.',
    telegram: 'Open in Telegram',
    browser: 'Open in the browser',
    qr: 'QR code: {link}',
  },
  student: {
    eyebrow: 'for students',
    title: 'student app',
    text: 'This is the real Mini App, the one the bot opens in Telegram. Here it runs in your browser, as a guest.',
    steps: [
      'A level test of 15 questions, from A1 to C1.',
      'The CEFR level and a PDF with every answer: in Telegram the bot sends it to the chat, here it downloads.',
      'Flashcard decks for every level. The card turns over and reads the word aloud.',
    ],
    pick: 'School',
    frame: 'Student app of {school}',
    full: 'Open full screen',
  },
  teacher: {
    eyebrow: 'for teachers',
    title: 'dashboard',
    text: 'No sign-up: one button makes a school that lives for an hour, with groups, students and results. If you took the test above, your result is there too.',
    steps: [
      'Move students between groups, download their PDFs.',
      'Upload your own test as a .txt file. If something is wrong, the error names the line.',
      'Add a flashcard deck: students of the school get it at once.',
    ],
    frame: 'Teacher dashboard',
    full: 'Open the dashboard',
    narrow: 'The dashboard needs a wider screen, so it opens in a new tab.',
  },
  how: {
    eyebrow: 'under the hood',
    title: 'how it works',
    text: 'One small server runs both schools. Each part does one job.',
    parts: {
      telegram: 'sends every message to the bot by webhook',
      browser: 'this page, the Mini App, the dashboard',
      cloudflare: 'DNS and HTTPS in front of the server',
      nginx: 'static pages; passes /api to the API',
      api: 'FastAPI and aiogram: both bots, the apps and the live log in one process',
      postgres: 'schools, students, tests, results, decks',
      redis: 'guest sessions in the browser, the live log',
    },
    facts: [
      'Both bots share one aiogram Dispatcher. Each update comes by webhook with a secret, and the school comes with it.',
      "Inside Telegram the app proves who the student is with initData: signed by the school's bot token, checked by HMAC.",
      'Every row belongs to a school, and every query asks for it. A background task deletes a sandbox with all its rows when its hour is up.',
      'The flashcard backs and the audio were made once by a script with OpenAI models, and I checked them by hand. The app itself calls no model.',
      'The tests run against a real PostgreSQL, not a mock.',
    ],
  },
  journal: {
    label: 'Live log of the server',
    live: 'live',
    connecting: 'connecting',
    empty: 'Quiet for now. Open a school below and your steps show up here, without your name.',
    note: 'Real events from every visitor: the school and the step, never a person.',
  },
  footer: {
    source: 'Source on GitHub',
  },
  notFound: {
    title: 'Page not found',
    text: 'No such page here.',
    back: 'To the main page',
  },
};

export type Dict = typeof en;

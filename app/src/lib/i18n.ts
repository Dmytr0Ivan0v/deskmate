import { telegramLang } from './telegram';

const en = {
  loading: 'Loading',
  unknownSchool: 'No such school.',
  levels: 'CEFR levels',
  mini: {
    role: 'Student',
    title: 'Learn English with us',
    lead: 'Find your level in a short test, then practise words with flashcards.',
    test: {
      title: 'Level test',
      text: 'Find out where you are on the CEFR scale.',
      facts: ['15 questions', 'A1-C1', 'PDF result'],
      start: 'Start the test',
    },
    cards: {
      title: 'Flashcards',
      text: 'Ready decks for every level, with audio.',
      word: 'deskmate',
      meaning: 'a classmate who shares your desk',
      open: 'Open decks',
    },
  },
  test: {
    exit: 'Exit the test',
    question: 'Question {n} of {total}',
    back: 'Back',
    next: 'Next',
    finish: 'Finish',
  },
  result: {
    title: 'Your level',
    right: '{right} of {total} right',
    pdf: 'Download PDF',
    sending: 'Sending the PDF to the chat',
    sent: 'The PDF is in your chat with the bot.',
    failed: "Couldn't send the PDF.",
    retry: 'Try again',
    again: 'Take the test again',
    home: 'Back to start',
    names: {
      A1: 'Beginner',
      A2: 'Elementary',
      B1: 'Intermediate',
      B2: 'Upper-Intermediate',
      C1: 'Advanced',
    } as Record<string, string>,
  },
  errors: {
    generic: 'Something went wrong. Try again.',
    noTest: 'The school has no test yet.',
  },
  dashboard: {
    role: 'Teacher',
    stats: { students: 'Students', groups: 'Groups', taken: 'Tests taken', level: 'Average level' },
    sections: {
      students: {
        title: 'Students',
        empty: 'No students yet',
        text: 'Students appear here after they open the bot and take the test.',
      },
      groups: {
        title: 'Groups',
        empty: 'No groups yet',
        text: 'Put students into groups to see their results together.',
      },
      results: {
        title: 'Results',
        empty: 'No results yet',
        text: 'Level test results appear here as students finish the test.',
      },
      tests: {
        title: 'Tests',
        empty: 'No tests yet',
        text: 'Upload a level test as a .txt file: questions, options and the right answer.',
      },
    },
    upload: 'Upload .txt',
  },
};

export type Dict = typeof en;

const uk: Dict = {
  loading: 'Завантаження',
  unknownSchool: 'Такої школи немає.',
  levels: 'Рівні CEFR',
  mini: {
    role: 'Учень',
    title: 'Вчимо англійську разом',
    lead: 'Дізнайтеся свій рівень у короткому тесті, потім повторюйте слова на флешкартках.',
    test: {
      title: 'Тест рівня',
      text: 'Дізнайтеся, де ви на шкалі CEFR.',
      facts: ['15 питань', 'A1-C1', 'PDF з результатом'],
      start: 'Почати тест',
    },
    cards: {
      title: 'Флешкартки',
      text: 'Готові колоди для кожного рівня, з озвученням.',
      word: 'deskmate',
      meaning: 'сусід по парті',
      open: 'Відкрити колоди',
    },
  },
  test: {
    exit: 'Вийти з тесту',
    question: 'Питання {n} з {total}',
    back: 'Назад',
    next: 'Далі',
    finish: 'Завершити',
  },
  result: {
    title: 'Ваш рівень',
    right: '{right} з {total} правильно',
    pdf: 'Завантажити PDF',
    sending: 'Надсилаю PDF у чат',
    sent: 'PDF у вашому чаті з ботом.',
    failed: 'Не вдалося надіслати PDF.',
    retry: 'Спробувати ще',
    again: 'Пройти тест ще раз',
    home: 'На початок',
    names: {
      A1: 'Початковий',
      A2: 'Елементарний',
      B1: 'Середній',
      B2: 'Вище середнього',
      C1: 'Просунутий',
    },
  },
  errors: {
    generic: 'Щось пішло не так. Спробуйте ще раз.',
    noTest: 'У школи ще немає тесту.',
  },
  dashboard: {
    role: 'Вчитель',
    stats: { students: 'Учні', groups: 'Групи', taken: 'Пройдено тестів', level: 'Середній рівень' },
    sections: {
      students: {
        title: 'Учні',
        empty: 'Учнів поки немає',
        text: 'Учні з’являться тут, коли відкриють бота і пройдуть тест.',
      },
      groups: {
        title: 'Групи',
        empty: 'Груп поки немає',
        text: 'Об’єднайте учнів у групи, щоб бачити їхні результати разом.',
      },
      results: {
        title: 'Результати',
        empty: 'Результатів поки немає',
        text: 'Результати тесту рівня з’являться тут, щойно учні його пройдуть.',
      },
      tests: {
        title: 'Тести',
        empty: 'Тестів поки немає',
        text: 'Завантажте тест рівня файлом .txt: питання, варіанти і правильна відповідь.',
      },
    },
    upload: 'Завантажити .txt',
  },
};

export type Lang = 'en' | 'uk';

// ?lang=uk from the outer page, else the language of the user's Telegram app
export function langFromUrl(): Lang {
  const lang = new URLSearchParams(location.search).get('lang') ?? telegramLang();
  return lang === 'uk' ? 'uk' : 'en';
}

export function dictFor(lang: Lang): Dict {
  return lang === 'uk' ? uk : en;
}

// fill('{n} of {total}', {n: 3, total: 15})
export function fill(template: string, values: Record<string, string | number>): string {
  return template.replace(/\{(\w+)\}/g, (_, key: string) => String(values[key] ?? ''));
}

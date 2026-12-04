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
      questions: 'Questions: {n}',
      facts: ['A1-C1', 'PDF result'],
      start: 'Start the test',
    },
    cards: {
      title: 'Flashcards',
      text: 'Ready decks for every level, with audio.',
      word: 'deskmate',
      meaning: 'a classmate who shares your desk',
      open: 'Open decks',
      count: 'Cards: {n}',
      own: "Teacher's deck",
      exit: 'Back',
      card: 'Card {n} of {total}',
      flip: 'Show the meaning',
      turn: 'Turn the card',
      listen: 'Listen',
      aiVoice: 'The voice is AI-generated.',
      learn: 'Still learning',
      know: 'I know it',
      done: 'You know {known} of {total}',
      repeat: 'Repeat the rest: {n}',
      again: 'Start over',
      decks: 'Back to decks',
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
    start: {
      title: "The teacher's side",
      text: 'One button makes a demo school for an hour, with groups, students and their results. If you took the test in this browser, your result is there too.',
      note: 'No sign-up. After an hour the school is deleted with everything in it.',
      open: 'Open a demo school',
      busy: 'Too many demo schools are open right now. Try again in a few minutes.',
      often: 'Too many requests from your address. Try again in a minute.',
    },
    left: '{n} min left',
    studentApp: {
      title: 'Student app',
      text: 'Take the test as a student of this school, then come back: the result is here.',
      open: 'Open',
    },
    stats: { students: 'Students', groups: 'Groups', taken: 'Tests taken', level: 'Average level' },
    sections: { students: 'Students', groups: 'Groups', results: 'Results', tests: 'Tests', decks: 'Decks' },
    columns: {
      name: 'Name',
      group: 'Group',
      level: 'Level',
      date: 'Date',
      student: 'Student',
      test: 'Test',
      score: 'Score',
      questions: 'Questions',
      added: 'Added',
      deck: 'Deck',
      cards: 'Cards',
    },
    you: 'you',
    noGroup: 'No group',
    groupOf: 'Group of {name}',
    notTaken: 'Not taken',
    members: 'Students: {n}',
    ungrouped: 'Not in a group',
    pdf: 'PDF of {name}',
    current: 'Current',
    upload: {
      title: 'Upload a test',
      text: 'Students take the newest test. A .txt file, one item per line:',
      button: 'Upload .txt',
      uploading: 'Uploading',
      done: '"{name}" is the current test now.',
      errors: {
        format: 'Line {line}: {reason}',
        too_big: 'The file is over {kb} KB.',
        too_many: 'A test has at most {max} questions.',
        name_taken: 'There is a test named "{name}" already.',
        encoding: 'The file is not UTF-8 text.',
      } as Record<string, string>,
    },
    decks: {
      title: 'Add a deck',
      text: "One card per line: the word, a dash, the meaning. Students hear the word in their browser's voice.",
      name: 'Deck name',
      cards: 'Cards',
      button: 'Add deck',
      adding: 'Adding',
      done: '"{name}" is in the student app now.',
      ready: 'Ready, with an AI voice',
      own: 'Yours',
      errors: {
        no_name: 'Give the deck a name.',
        format: 'Line {line}: {reason}',
        too_many_cards: 'A deck has at most {max} cards.',
        name_taken: 'There is a deck named "{name}" already.',
      } as Record<string, string>,
    },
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
      questions: 'Питань: {n}',
      facts: ['A1-C1', 'PDF з результатом'],
      start: 'Почати тест',
    },
    cards: {
      title: 'Флешкартки',
      text: 'Готові колоди для кожного рівня, з озвученням.',
      word: 'deskmate',
      meaning: 'сусід по парті',
      open: 'Відкрити колоди',
      count: 'Карток: {n}',
      own: 'Колода вчителя',
      exit: 'Назад',
      card: 'Картка {n} з {total}',
      flip: 'Показати значення',
      turn: 'Перевернути картку',
      listen: 'Прослухати',
      aiVoice: 'Голос згенеровано ШІ.',
      learn: 'Ще вчу',
      know: 'Знаю',
      done: 'Ви знаєте {known} з {total}',
      repeat: 'Повторити решту: {n}',
      again: 'Почати спочатку',
      decks: 'До колод',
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
    start: {
      title: 'Кабінет вчителя',
      text: 'Одна кнопка створює демо-школу на годину: з групами, учнями та їхніми результатами. Якщо ви проходили тест у цьому браузері, ваш результат теж буде там.',
      note: 'Без реєстрації. За годину школа видаляється разом з усім, що в ній є.',
      open: 'Відкрити демо-школу',
      busy: 'Зараз відкрито забагато демо-шкіл. Спробуйте за кілька хвилин.',
      often: 'Забагато запитів з вашої адреси. Спробуйте за хвилину.',
    },
    left: 'Залишилось {n} хв',
    studentApp: {
      title: 'Застосунок учня',
      text: 'Пройдіть тест як учень цієї школи й поверніться: результат буде тут.',
      open: 'Відкрити',
    },
    stats: { students: 'Учні', groups: 'Групи', taken: 'Пройдено тестів', level: 'Середній рівень' },
    sections: { students: 'Учні', groups: 'Групи', results: 'Результати', tests: 'Тести', decks: 'Колоди' },
    columns: {
      name: 'Ім’я',
      group: 'Група',
      level: 'Рівень',
      date: 'Дата',
      student: 'Учень',
      test: 'Тест',
      score: 'Результат',
      questions: 'Питань',
      added: 'Додано',
      deck: 'Колода',
      cards: 'Карток',
    },
    you: 'ви',
    noGroup: 'Без групи',
    groupOf: 'Група: {name}',
    notTaken: 'Не проходив',
    members: 'Учнів: {n}',
    ungrouped: 'Без групи',
    pdf: 'PDF: {name}',
    current: 'Поточний',
    upload: {
      title: 'Завантажити тест',
      text: 'Учні проходять найновіший тест. Файл .txt, по одному пункту в рядку:',
      button: 'Завантажити .txt',
      uploading: 'Завантажую',
      done: '«{name}» тепер поточний тест.',
      errors: {
        format: 'Рядок {line}: {reason}',
        too_big: 'Файл більший за {kb} КБ.',
        too_many: 'У тесті щонайбільше {max} питань.',
        name_taken: 'Тест «{name}» вже є.',
        encoding: 'Файл не в кодуванні UTF-8.',
      },
    },
    decks: {
      title: 'Додати колоду',
      text: 'Одна картка в рядку: слово, тире, значення. Учні чують слово голосом свого браузера.',
      name: 'Назва колоди',
      cards: 'Картки',
      button: 'Додати колоду',
      adding: 'Додаю',
      done: '«{name}» вже в застосунку учня.',
      ready: 'Готова, з голосом ШІ',
      own: 'Ваша',
      errors: {
        no_name: 'Назвіть колоду.',
        format: 'Рядок {line}: {reason}',
        too_many_cards: 'У колоді щонайбільше {max} карток.',
        name_taken: 'Колода «{name}» вже є.',
      },
    },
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

// '4 Dec, 14:39' in the reader's time zone
export function formatDate(iso: string, lang: Lang): string {
  return new Intl.DateTimeFormat(lang === 'uk' ? 'uk' : 'en-GB', {
    day: 'numeric',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(iso));
}

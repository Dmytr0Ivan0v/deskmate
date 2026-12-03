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

// ?lang=uk; the outer page passes its own language, Telegram will pass the user's one
export function langFromUrl(): Lang {
  return new URLSearchParams(location.search).get('lang') === 'uk' ? 'uk' : 'en';
}

export function dictFor(lang: Lang): Dict {
  return lang === 'uk' ? uk : en;
}

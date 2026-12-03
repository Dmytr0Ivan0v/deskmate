// Who made the project and where the rest of the work is.
export const PROFILE = {
  name: { en: 'Dmytro Ivanov', uk: 'Дмитро Іванов' },
  handle: 'dmytro_ivanov',
  repo: 'deskmate',
  portfolio: 'https://devspace.pp.ua',
  source: 'https://github.com/Dmytr0Ivan0v/deskmate',
};

// the portfolio in the same language
export function portfolioUrl(lang: string): string {
  return lang === 'en' ? `${PROFILE.portfolio}/` : `${PROFILE.portfolio}/${lang}/`;
}

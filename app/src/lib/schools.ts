export interface School {
  slug: string;
  name: string;
  accent: string;
}

// the CSP allows no inline styles, the CSSOM is fine
export function paintSchool(school: Pick<School, 'accent'>): void {
  document.documentElement.style.setProperty('--accent', school.accent);
}

export interface School {
  slug: string;
  name: string;
  accent: string;
}

export async function getSchools(): Promise<School[]> {
  const response = await fetch('/api/schools');
  if (!response.ok) throw new Error(`/api/schools: ${response.status}`);
  return (await response.json()) as School[];
}

// ?school=maple; null when the page is opened without one or the slug is unknown
export async function schoolFromUrl(): Promise<School | null> {
  const slug = new URLSearchParams(location.search).get('school');
  return (await getSchools()).find((s) => s.slug === slug) ?? null;
}

// the CSP allows no inline styles, the CSSOM is fine
export function paintSchool(school: School): void {
  document.documentElement.style.setProperty('--accent', school.accent);
}

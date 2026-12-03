import type { School } from './schools';

export interface Student {
  name: string;
}

export interface Question {
  id: number;
  number: number;
  text: string;
  options: Record<string, string>; // {A: 'am', B: 'is'}
}

export interface LevelTest {
  id: number;
  name: string;
  questions: Question[];
}

export interface Result {
  right: number;
  total: number;
  level: string;
}

// the API answers errors with {detail: 'code'}: 'school', 'no_student', 'unanswered'
export class ApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, code: string) {
    super(`${status} ${code}`);
    this.status = status;
    this.code = code;
  }
}

async function call<T>(slug: string, path: string, method = 'GET', body?: unknown): Promise<T> {
  const init: RequestInit = { method };
  if (body !== undefined) {
    init.headers = { 'Content-Type': 'application/json' };
    init.body = JSON.stringify(body);
  }
  const response = await fetch(`/api/mini/${encodeURIComponent(slug)}${path}`, init);
  if (!response.ok) {
    const error = (await response.json().catch(() => ({}))) as { detail?: string };
    throw new ApiError(response.status, error.detail ?? '');
  }
  return (await response.json()) as T;
}

// outside Telegram: the cookie makes this browser a guest student of the school
export function openBrowser(slug: string): Promise<{ school: School; student: Student }> {
  return call(slug, '/browser', 'POST');
}

export function getTest(slug: string): Promise<LevelTest> {
  return call(slug, '/test');
}

export async function startAttempt(slug: string, testId: number): Promise<number> {
  return (await call<{ id: number }>(slug, '/attempts', 'POST', { test_id: testId })).id;
}

export function answer(slug: string, attempt: number, question: number, choice: string): Promise<{ answered: number }> {
  return call(slug, `/attempts/${attempt}/answers/${question}`, 'PUT', { choice });
}

export function finish(slug: string, attempt: number): Promise<Result> {
  return call(slug, `/attempts/${attempt}/finish`, 'POST');
}

export function pdfUrl(slug: string, attempt: number, lang: string): string {
  return `/api/mini/${encodeURIComponent(slug)}/attempts/${attempt}/pdf?lang=${lang}`;
}

import { request } from './api';
import type { School } from './schools';
import { initData } from './telegram';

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

async function call<T>(slug: string, path: string, method = 'GET', body?: unknown): Promise<T> {
  const headers: Record<string, string> = {};
  // inside Telegram the signed initData says who the student is, outside a cookie does
  if (initData) headers['Authorization'] = `tma ${initData}`;
  const init: RequestInit = { method, headers };
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
    init.body = JSON.stringify(body);
  }
  return request(`/api/mini/${encodeURIComponent(slug)}${path}`, init);
}

// the student of the school: the Telegram user, or a guest kept by a cookie in a browser
// questions: of the school's current test
export function openApp(
  slug: string,
): Promise<{ school: School; student: Student; telegram: boolean; questions: number }> {
  return call(slug, '/open', 'POST');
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

// inside Telegram: the PDF goes to the chat with the school's bot, once an attempt
export function sendPdf(slug: string, attempt: number, lang: string): Promise<{ sent: boolean }> {
  return call(slug, `/attempts/${attempt}/send?lang=${lang}`, 'POST');
}

export interface DeckSummary {
  id: number;
  name: string;
  level: string | null; // a ready deck's level; null: the teacher's own
  cards: number;
}

export interface Card {
  id: number;
  term: string;
  meaning: string;
  translation: string | null;
  audio: string | null; // an mp3 under /audio/, made by an AI voice; null: the browser reads the term
}

export interface Deck {
  id: number;
  name: string;
  level: string | null;
  cards: Card[];
}

export function getDecks(slug: string): Promise<DeckSummary[]> {
  return call(slug, '/decks');
}

export function getDeck(slug: string, deck: number): Promise<Deck> {
  return call(slug, `/decks/${deck}`);
}

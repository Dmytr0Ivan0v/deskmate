import { request } from './api';
import type { School } from './schools';

export interface Group {
  id: number;
  name: string;
  students: number;
  level: string | null; // of the students' latest results together; null: nobody took the test
}

export interface Student {
  id: number;
  name: string;
  group_id: number | null;
  you: boolean; // the visitor: their own results were copied in, the student link opens as them
}

export interface Result {
  id: number;
  student_id: number;
  test_id: number;
  right: number;
  total: number;
  level: string;
  finished_at: string;
}

export interface Test {
  id: number;
  name: string;
  questions: number;
  created_at: string;
  current: boolean; // the newest: the one students take
  own: boolean; // uploaded by the teacher; false: the level test the school started with
}

export interface Deck {
  id: number;
  name: string;
  level: string | null; // a ready deck's level; null: the teacher's own
  cards: number;
  created_at: string;
}

export interface Board {
  school: School & { expires_at: string };
  stats: { students: number; groups: number; taken: number; level: string | null };
  groups: Group[];
  students: Student[];
  results: Result[]; // the newest first
  tests: Test[];
  decks: Deck[]; // the ready ones by level, then the teacher's
  limits: { tests: number; decks: number }; // the most of the teacher's own in one sandbox
}

const API = '/api/dashboard';

// this browser has no live sandbox: the colour the one it makes will have
export interface Start {
  start: { accent: string };
}

export function getBoard(): Promise<Board | Start> {
  return request(API);
}

// a sandbox school for an hour; the live one if this browser has it
export function openSandbox(): Promise<Board> {
  return request(`${API}/sandbox`, { method: 'POST' });
}

export function moveStudent(student: number, group: number | null): Promise<Board> {
  return request(`${API}/students/${student}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ group_id: group }),
  });
}

// the bytes as they are, so the server sees a file that is not UTF-8; it names the test after Name: or the file
export function uploadTest(file: File): Promise<Board> {
  return request(`${API}/tests?name=${encodeURIComponent(file.name)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'text/plain' },
    body: file,
  });
}

// by hand, one card per line: 'word - meaning'
export function addDeck(name: string, text: string): Promise<Board> {
  return request(`${API}/decks`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, text }),
  });
}

export function pdfUrl(attempt: number, lang: string): string {
  return `${API}/attempts/${attempt}/pdf?lang=${lang}`;
}

export function studentAppUrl(slug: string, lang: string): string {
  return `/mini/?school=${encodeURIComponent(slug)}&lang=${lang}`;
}

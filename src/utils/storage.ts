import { Question, QuizResult } from '../types/quiz';

const STORAGE_KEY_QUESTIONS = 'cpns_drill_questions_v42_unique_1846';
const STORAGE_KEY_RESULTS = 'cpns_drill_results_v4';
const STORAGE_KEY_BOOKMARKS = 'cpns_drill_bookmarks_v4';
const STORAGE_KEY_DRILL_HISTORY = 'cpns_drill_history_v1';
const STORAGE_KEY_CAT_SEEN = 'cpns_cat_seen_ids_v1';

async function loadMegaBank(): Promise<Question[]> {
  const mod = await import('../data/megaBank');
  return mod.generateMegaBank();
}

export interface DrillHistoryRecord {
  answeredAt: number;
  isCorrect: boolean;
  selectedOption: string;
}

export function getDrillHistory(): Record<string, DrillHistoryRecord> {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_DRILL_HISTORY);
    return raw ? JSON.parse(raw) : {};
  } catch (e) {
    return {};
  }
}

export function recordDrillAnswer(questionId: string, isCorrect: boolean, selectedOption: string): Record<string, DrillHistoryRecord> {
  const current = getDrillHistory();
  current[questionId] = {
    answeredAt: Date.now(),
    isCorrect,
    selectedOption
  };
  localStorage.setItem(STORAGE_KEY_DRILL_HISTORY, JSON.stringify(current));
  return current;
}

export function clearDrillHistory(): void {
  localStorage.removeItem(STORAGE_KEY_DRILL_HISTORY);
}

export function getStoredQuestions(): Question[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_QUESTIONS);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch (e) {
    console.error('Failed to load questions from localStorage', e);
    return [];
  }
}

export async function getStoredQuestionsAsync(): Promise<Question[]> {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_QUESTIONS);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed) && parsed.length >= 1500) {
        return parsed;
      }
    }
    const megaBank = await loadMegaBank();
    try {
      localStorage.setItem(STORAGE_KEY_QUESTIONS, JSON.stringify(megaBank));
    } catch (storageErr) {
      console.warn('localStorage quota exceeded for megaBank cache, serving from split chunk', storageErr);
    }
    return megaBank;
  } catch (e) {
    console.error('Failed to load questions', e);
    return await loadMegaBank();
  }
}

export function saveQuestion(newQuestion: Question): Question[] {
  const current = getStoredQuestions();
  const updated = [newQuestion, ...current.filter(q => q.id !== newQuestion.id)];
  try {
    localStorage.setItem(STORAGE_KEY_QUESTIONS, JSON.stringify(updated));
  } catch {}
  return updated;
}

export function importQuestions(importedList: Question[]): Question[] {
  const current = getStoredQuestions();
  const currentIds = new Set(current.map(q => q.id));
  const newValid = importedList.filter(q => q && q.id && !currentIds.has(q.id));
  const updated = [...newValid, ...current];
  try {
    localStorage.setItem(STORAGE_KEY_QUESTIONS, JSON.stringify(updated));
  } catch {}
  return updated;
}

export async function resetToDefaultMegaBankAsync(): Promise<Question[]> {
  const megaBank = await loadMegaBank();
  try {
    localStorage.setItem(STORAGE_KEY_QUESTIONS, JSON.stringify(megaBank));
  } catch {}
  return megaBank;
}

export function getStoredResults(): QuizResult[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_RESULTS);
    return raw ? JSON.parse(raw) : [];
  } catch (e) {
    console.error('Failed to load results', e);
    return [];
  }
}

export function saveQuizResult(result: QuizResult): QuizResult[] {
  const current = getStoredResults();
  const updated = [result, ...current];
  localStorage.setItem(STORAGE_KEY_RESULTS, JSON.stringify(updated));
  return updated;
}

export function getBookmarkedIds(): string[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_BOOKMARKS);
    return raw ? JSON.parse(raw) : [];
  } catch (e) {
    return [];
  }
}

export function toggleBookmark(questionId: string): string[] {
  const current = getBookmarkedIds();
  const next = current.includes(questionId)
    ? current.filter(id => id !== questionId)
    : [...current, questionId];
  localStorage.setItem(STORAGE_KEY_BOOKMARKS, JSON.stringify(next));
  return next;
}

export function getCatSeenIds(): string[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_CAT_SEEN);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function addCatSeenIds(ids: string[]): string[] {
  const merged = Array.from(new Set([...getCatSeenIds(), ...ids]));
  try {
    localStorage.setItem(STORAGE_KEY_CAT_SEEN, JSON.stringify(merged));
  } catch {}
  return merged;
}

export function clearCatSeenIds(): void {
  try {
    localStorage.removeItem(STORAGE_KEY_CAT_SEEN);
  } catch {}
}

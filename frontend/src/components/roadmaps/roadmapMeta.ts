import type { BeatStatus } from '../../api';

export const difficultyLabels: Record<string, string> = {
  beginners: 'Для начинающих',
  easy: 'Простой',
  medium: 'Средний',
  hard: 'Сложный',
};

const difficultyOrder: Record<string, number> = {
  beginners: 0,
  easy: 1,
  medium: 2,
  hard: 3,
};

export function compareDifficulty(a: string, b: string): number {
  return (difficultyOrder[a] ?? 100) - (difficultyOrder[b] ?? 100);
}

export const statusLabels: Record<BeatStatus, string> = {
  passed: 'Пройден',
  unlocked: 'Открыт',
  locked: 'Закрыт',
};

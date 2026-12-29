import { useCallback } from 'react';
import { getRating } from '../../api';
import { useApiResource } from '../../hooks/useApiResource';
import { formatPoints } from '../../utils/formatPoints';
import { ResourceState } from '../ResourceState';
import { SectionHeader } from './SectionHeader';

export function RatingList() {
  const request = useCallback((signal: AbortSignal) => getRating(signal), []);
  const { state, retry } = useApiResource(request);

  return (
    <section className="content-section" aria-labelledby="rating-title">
      <div className="section-inner">
        <SectionHeader
          index="04"
          label="Рейтинг"
          title="Рейтинг участников"
          description="Результаты пользователей по очкам опыта."
          titleId="rating-title"
        />
        <ResourceState
          state={state}
          loadingText="Загружаем рейтинг…"
          emptyText="Рейтинг пока пуст."
          errorText="Не удалось загрузить рейтинг."
          isEmpty={(rating) => rating.length === 0}
          onRetry={retry}
        >
          {(rating) => (
            <ol className="rating-list">
              {rating.map((entry, index) => (
                <li key={entry.login}>
                  <span className="rating-position">{String(index + 1).padStart(2, '0')}</span>
                  <span className="rating-login">{entry.login}</span>
                  <span className="rating-points">{formatPoints(entry.exp_points)}</span>
                </li>
              ))}
            </ol>
          )}
        </ResourceState>
      </div>
    </section>
  );
}

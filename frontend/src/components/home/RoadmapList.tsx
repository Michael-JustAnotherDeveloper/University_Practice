import { useCallback } from 'react';
import { Link } from 'react-router-dom';
import { getRoadmaps } from '../../api';
import { useApiResource } from '../../hooks/useApiResource';
import { ResourceState } from '../ResourceState';
import { SectionHeader } from './SectionHeader';

const difficultyLabels: Record<string, string> = {
  beginners: 'Для начинающих',
  easy: 'Простой',
  medium: 'Средний',
  hard: 'Сложный',
};

export function RoadmapList() {
  const request = useCallback((signal: AbortSignal) => getRoadmaps(signal), []);
  const { state, retry } = useApiResource(request);

  return (
    <section className="content-section" aria-labelledby="roadmaps-title">
      <div className="section-inner">
        <SectionHeader
          index="03"
          label="Roadmap"
          title="Учебные маршруты"
          description="Последовательности уровней для освоения тем."
          titleId="roadmaps-title"
        />
        <ResourceState
          state={state}
          loadingText="Загружаем учебные маршруты…"
          emptyText="Маршруты пока не добавлены."
          errorText="Не удалось загрузить учебные маршруты."
          isEmpty={(roadmaps) => roadmaps.length === 0}
          onRetry={retry}
        >
          {(roadmaps) => (
            <ol className="roadmap-list">
              {roadmaps.map((roadmap, index) => (
                <li key={roadmap.rid}>
                  <Link to={`/roadmaps/${roadmap.rid}`}>
                    <span className="roadmap-index">{String(index + 1).padStart(2, '0')}</span>
                    <strong>{roadmap.name}</strong>
                    <span className="roadmap-difficulty">
                      {difficultyLabels[roadmap.difficulty] ?? roadmap.difficulty}
                    </span>
                    <span className="row-action">Открыть</span>
                  </Link>
                </li>
              ))}
            </ol>
          )}
        </ResourceState>
      </div>
    </section>
  );
}

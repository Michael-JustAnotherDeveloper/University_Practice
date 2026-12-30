import { useCallback, useEffect, useRef, useState } from 'react';
import { getRating } from '../api';
import type { RatingEntry } from '../api';
import { ResourceState } from '../components/ResourceState';
import { useApiResource } from '../hooks/useApiResource';
import { useReducedMotion } from '../hooks/useReducedMotion';
import { formatPoints } from '../utils/formatPoints';

function RatingBoard({ rating }: { rating: RatingEntry[] }) {
  const listRef = useRef<HTMLOListElement>(null);
  const reducedMotion = useReducedMotion();
  const [animationsActive, setAnimationsActive] = useState(false);

  useEffect(() => {
    const list = listRef.current;
    if (!list) return;
    let intersecting = false;
    const syncAnimation = () => {
      setAnimationsActive(intersecting && !document.hidden && !reducedMotion);
    };
    const observer = new IntersectionObserver(([entry]) => {
      intersecting = entry.isIntersecting;
      syncAnimation();
    });
    observer.observe(list);
    document.addEventListener('visibilitychange', syncAnimation);
    syncAnimation();
    return () => {
      observer.disconnect();
      document.removeEventListener('visibilitychange', syncAnimation);
    };
  }, [reducedMotion]);

  return (
    <ol
      ref={listRef}
      className="rating-board-list"
      data-animations={animationsActive ? 'active' : 'paused'}
    >
      {rating.map((entry, index) => (
        <li
          className={`rating-entry${index < 5 ? ' top-five' : ''}${index === 0 ? ' top-one' : ''}`}
          key={entry.login}
        >
          <span className="rating-position" aria-label={`Место ${index + 1}`}>
            {String(index + 1).padStart(2, '0')}
          </span>
          <span className="rating-login">
            {entry.login}
            {index === 0 ? <span className="rating-leader">Лидер</span> : null}
          </span>
          <span className="rating-points">{formatPoints(entry.exp_points)}</span>
        </li>
      ))}
    </ol>
  );
}

export function RatingPage() {
  const request = useCallback((signal: AbortSignal) => getRating(signal), []);
  const { state, retry } = useApiResource(request);

  return (
    <section className="page rating-page" aria-labelledby="rating-page-title">
      <p className="eyebrow">Достижения</p>
      <h1 id="rating-page-title">Рейтинг участников</h1>
      <p className="page-description">
        До 50 пользователей с наибольшим количеством очков опыта. Первые пять мест отмечены световой обводкой.
      </p>
      <ResourceState
        state={state}
        loadingText="Загружаем рейтинг…"
        emptyText="Рейтинг пока пуст."
        errorText="Не удалось загрузить рейтинг."
        isEmpty={(rating) => rating.length === 0}
        onRetry={retry}
      >
        {(rating) => <RatingBoard rating={rating} />}
      </ResourceState>
    </section>
  );
}

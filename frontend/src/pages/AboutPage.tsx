import { useCallback } from 'react';
import { Link } from 'react-router-dom';
import { getAbout } from '../api';
import { ResourceState } from '../components/ResourceState';
import { useApiResource } from '../hooks/useApiResource';

export function AboutPage() {
  const request = useCallback((signal: AbortSignal) => getAbout(signal), []);
  const { state, retry } = useApiResource(request);

  return (
    <section className="page about-page" aria-labelledby="about-page-title">
      <p className="eyebrow">Платформа</p>
      <h1 id="about-page-title">О проекте</h1>
      <p className="page-description">
        Обучающая платформа университета со статьями, последовательными маршрутами и рейтингом участников.
      </p>
      <ResourceState
        state={state}
        loadingText="Загружаем информацию о проекте…"
        emptyText="Информация о проекте пока не добавлена."
        errorText="Не удалось загрузить информацию о проекте."
        isEmpty={(about) => !about.developer && !about.feedback && !about.license}
        onRetry={retry}
      >
        {(about) => (
          <div className="about-content">
            <dl className="profile-details about-details">
              <div>
                <dt>Разработчик</dt>
                <dd>{about.developer}</dd>
              </div>
              <div>
                <dt>Обратная связь</dt>
                <dd>
                  <a className="about-feedback" href={about.feedback} target="_blank" rel="noreferrer">
                    {about.feedback}
                  </a>
                </dd>
              </div>
              <div>
                <dt>Лицензия</dt>
                <dd>{about.license}</dd>
              </div>
            </dl>
            <div className="page-actions">
              <Link className="button button-primary" to="/roadmaps">Перейти к маршрутам</Link>
              <Link className="button button-secondary" to="/articles">Читать статьи</Link>
            </div>
          </div>
        )}
      </ResourceState>
    </section>
  );
}

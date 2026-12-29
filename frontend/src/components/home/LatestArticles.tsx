import { useCallback } from 'react';
import { getLatestArticles } from '../../api';
import { useApiResource } from '../../hooks/useApiResource';
import { formatReadingTime } from '../../utils/formatReadingTime';
import { ResourceState } from '../ResourceState';
import { ArticleLink } from '../articles/ArticleLink';
import { SectionHeader } from './SectionHeader';

export function LatestArticles() {
  const request = useCallback((signal: AbortSignal) => getLatestArticles(signal), []);
  const { state, retry } = useApiResource(request);

  return (
    <section className="content-section" aria-labelledby="latest-title">
      <div className="section-inner">
        <SectionHeader
          index="02"
          label="Статьи"
          title="Последние статьи"
          description="Свежие материалы платформы."
          titleId="latest-title"
        />
        <ResourceState
          state={state}
          loadingText="Загружаем последние статьи…"
          emptyText="Статей пока нет."
          errorText="Не удалось загрузить последние статьи."
          isEmpty={(articles) => articles.length === 0}
          onRetry={retry}
        >
          {(articles) => (
            <div className="article-stack">
              {articles.map((article, index) => (
                <article
                  className="stacked-article"
                  key={article.id}
                  style={{ top: `${88 + index * 8}px`, zIndex: index + 1 }}
                >
                  <ArticleLink article={article}>
                    <div className="stacked-article-meta">
                      <span>{String(index + 1).padStart(2, '0')}</span>
                      <span>{formatReadingTime(article.time_of_reading_minutes)}</span>
                    </div>
                    <h3>{article.title}</h3>
                    <span className="row-action">Читать в новой вкладке</span>
                  </ArticleLink>
                </article>
              ))}
            </div>
          )}
        </ResourceState>
      </div>
    </section>
  );
}

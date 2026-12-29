import { useCallback } from 'react';
import { useParams } from 'react-router-dom';
import { getArticle } from '../api';
import { ArticleOpenButton } from '../components/articles/ArticleOpenButton';
import { NotFoundPage } from '../components/Page';
import { ResourceState } from '../components/ResourceState';
import { useApiResource } from '../hooks/useApiResource';
import { formatReadingTime } from '../utils/formatReadingTime';

export function ArticlePage() {
  const { id } = useParams();
  const articleId = Number(id);
  const validId = Number.isInteger(articleId) && articleId > 0;
  const request = useCallback((signal: AbortSignal) => getArticle(articleId, signal), [articleId]);
  const { state, retry } = useApiResource(request, validId);

  if (!validId) return <NotFoundPage />;

  return (
    <section className="page article-page" aria-labelledby="article-title">
      <p className="eyebrow">Статья</p>
      <ResourceState
        state={state}
        loadingText="Загружаем статью…"
        emptyText="Статья недоступна."
        errorText="Не удалось загрузить статью."
        isEmpty={() => false}
        onRetry={retry}
      >
        {(article) => (
          <>
            <p className="article-meta">{formatReadingTime(article.time_of_reading_minutes)}</p>
            <h1 id="article-title">{article.title}</h1>
            <p className="page-description">
              Материал откроется в новой вкладке. При каждом открытии запрашивается новая ссылка.
            </p>
            <div className="page-actions">
              <ArticleOpenButton articleId={article.id} />
            </div>
          </>
        )}
      </ResourceState>
    </section>
  );
}

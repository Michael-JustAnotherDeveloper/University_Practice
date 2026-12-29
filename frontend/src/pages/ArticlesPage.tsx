import { useCallback } from 'react';
import { getLatestArticles, searchArticles } from '../api';
import { ArticleLink } from '../components/articles/ArticleLink';
import { ResourceState } from '../components/ResourceState';
import { useApiResource } from '../hooks/useApiResource';
import { useArticleQuery } from '../hooks/useArticleQuery';
import { formatReadingTime } from '../utils/formatReadingTime';

export function ArticlesPage() {
  const { inputValue, setInputValue, query } = useArticleQuery();
  const request = useCallback(
    (signal: AbortSignal) => query ? searchArticles(query, signal) : getLatestArticles(signal),
    [query],
  );
  const { state, retry } = useApiResource(request);

  return (
    <section className="page articles-page" aria-labelledby="articles-title">
      <p className="eyebrow">Материалы</p>
      <h1 id="articles-title">Статьи</h1>
      <p className="page-description">Последние материалы и поиск по названию.</p>
      <form className="search-form articles-search" role="search" onSubmit={(event) => event.preventDefault()}>
        <label htmlFor="articles-search-input">Название статьи</label>
        <input
          id="articles-search-input"
          type="search"
          value={inputValue}
          placeholder="Начните вводить название"
          onChange={(event) => setInputValue(event.target.value)}
        />
      </form>
      <p className="search-context">
        {query ? `Результаты поиска: ${query}` : 'Последние статьи'}
      </p>
      <ResourceState
        state={state}
        loadingText={query ? 'Ищем статьи…' : 'Загружаем последние статьи…'}
        emptyText={query ? 'По вашему запросу ничего не найдено.' : 'Статей пока нет.'}
        errorText={query ? 'Не удалось выполнить поиск.' : 'Не удалось загрузить последние статьи.'}
        isEmpty={(articles) => articles.length === 0}
        onRetry={retry}
      >
        {(articles) => (
          <>
            <p className="search-summary" role="status">Результатов: {articles.length}</p>
            <ul className="articles-list">
              {articles.map((article) => (
                <li key={article.id}>
                  <ArticleLink article={article}>
                    <span>
                      <span className="article-meta">
                        {formatReadingTime(article.time_of_reading_minutes)}
                      </span>
                      <strong>{article.title}</strong>
                    </span>
                    <span className="row-action">Читать в новой вкладке</span>
                  </ArticleLink>
                </li>
              ))}
            </ul>
          </>
        )}
      </ResourceState>
    </section>
  );
}

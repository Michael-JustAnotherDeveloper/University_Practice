import { useCallback } from 'react';
import { searchArticles } from '../../api';
import { useApiResource } from '../../hooks/useApiResource';
import { useArticleQuery } from '../../hooks/useArticleQuery';
import { formatReadingTime } from '../../utils/formatReadingTime';
import { ResourceState } from '../ResourceState';
import { ArticleLink } from '../articles/ArticleLink';
import { SectionHeader } from './SectionHeader';

export function SearchArticles() {
  const { inputValue, setInputValue, query } = useArticleQuery();
  const request = useCallback(
    (signal: AbortSignal) => searchArticles(query, signal),
    [query],
  );
  const { state, retry } = useApiResource(request, query.length > 0);

  return (
    <section className="content-section" aria-labelledby="search-title">
      <div className="section-inner">
        <SectionHeader
          index="01"
          label="Поиск"
          title="Поиск статей"
          description="Найдите материал по названию."
          titleId="search-title"
        />
        <form className="search-form" role="search" onSubmit={(event) => event.preventDefault()}>
          <label htmlFor="article-search">Название статьи</label>
          <input
            className="standalone-search-input"
            id="article-search"
            type="search"
            value={inputValue}
            placeholder="Начните вводить название"
            onChange={(event) => setInputValue(event.target.value)}
          />
        </form>
        {state.status === 'idle' ? (
          <div className="request-state">Последние статьи — ниже на странице.</div>
        ) : (
          <ResourceState
            state={state}
            loadingText="Ищем статьи…"
            emptyText="По вашему запросу ничего не найдено."
            errorText="Не удалось выполнить поиск."
            isEmpty={(articles) => articles.length === 0}
            onRetry={retry}
          >
            {(articles) => (
              <div>
                <p className="search-summary" role="status">
                  {`Найдено: ${articles.length}`}
                </p>
                <ul className="search-results">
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
              </div>
            )}
          </ResourceState>
        )}
      </div>
    </section>
  );
}

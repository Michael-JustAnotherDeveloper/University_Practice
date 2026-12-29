import type { ArticleOpenState } from '../../hooks/useArticleOpener';

type ArticleOpenFeedbackProps = {
  state: ArticleOpenState;
  onRetry: () => void;
};

export function ArticleOpenFeedback({ state, onRetry }: ArticleOpenFeedbackProps) {
  if (state.status === 'loading') {
    return <span className="article-open-status" role="status">Получаем ссылку…</span>;
  }

  if (state.status === 'idle') return null;

  return (
    <div className="article-open-error" role="alert">
      <span>{state.message}</span>
      {state.presignedUrl ? (
        <a className="article-direct-link" href={state.presignedUrl} target="_blank" rel="noreferrer">
          Открыть статью
        </a>
      ) : (
        <button className="button button-secondary" type="button" onClick={onRetry}>
          Повторить
        </button>
      )}
    </div>
  );
}

import { useArticleOpener } from '../../hooks/useArticleOpener';
import { ArticleOpenFeedback } from './ArticleOpenFeedback';

type ArticleOpenButtonProps = {
  articleId: number;
};

export function ArticleOpenButton({ articleId }: ArticleOpenButtonProps) {
  const { state, openArticle } = useArticleOpener();
  const loading = state.status === 'loading';

  return (
    <div className="article-open-button">
      <button
        className="button button-primary"
        type="button"
        disabled={loading}
        onClick={() => void openArticle(articleId)}
      >
        {loading ? 'Получаем ссылку…' : 'Читать в новой вкладке'}
      </button>
      <ArticleOpenFeedback state={state} onRetry={() => void openArticle(articleId)} />
    </div>
  );
}

import type { MouseEvent, ReactNode } from 'react';
import type { ArticleCard } from '../../api';
import { useArticleOpener } from '../../hooks/useArticleOpener';
import { ArticleOpenFeedback } from './ArticleOpenFeedback';

type ArticleLinkProps = {
  article: ArticleCard;
  children: ReactNode;
};

export function ArticleLink({ article, children }: ArticleLinkProps) {
  const { state, openArticle } = useArticleOpener();

  const open = (event: MouseEvent<HTMLAnchorElement>) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (state.status === 'loading') return;
    void openArticle(article.id);
  };

  return (
    <>
      <a href={`/articles/${article.id}`} aria-busy={state.status === 'loading'} onClick={open}>
        {children}
      </a>
      <ArticleOpenFeedback state={state} onRetry={() => void openArticle(article.id)} />
    </>
  );
}

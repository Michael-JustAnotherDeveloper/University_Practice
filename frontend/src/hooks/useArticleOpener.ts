import { useCallback, useState } from 'react';
import { getArticle } from '../api';

export type ArticleOpenState =
  | { status: 'idle' | 'loading'; message: ''; presignedUrl: null }
  | { status: 'error'; message: string; presignedUrl: string | null };

export function useArticleOpener() {
  const [state, setState] = useState<ArticleOpenState>({
    status: 'idle',
    message: '',
    presignedUrl: null,
  });

  const openArticle = useCallback(async (id: number) => {
    setState({ status: 'loading', message: '', presignedUrl: null });
    const articleWindow = window.open('about:blank', '_blank');
    if (articleWindow) articleWindow.opener = null;

    try {
      const article = await getArticle(id);
      if (!articleWindow) {
        setState({
          status: 'error',
          message: 'Браузер заблокировал новую вкладку. Откройте статью по прямой ссылке.',
          presignedUrl: article.presigned_url,
        });
        return;
      }

      articleWindow.location.replace(article.presigned_url);
      setState({ status: 'idle', message: '', presignedUrl: null });
    } catch {
      articleWindow?.close();
      setState({
        status: 'error',
        message: 'Не удалось получить ссылку на статью.',
        presignedUrl: null,
      });
    }
  }, []);

  return { state, openArticle };
}

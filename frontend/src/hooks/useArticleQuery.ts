import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';

export function useArticleQuery() {
  const [searchParams, setSearchParams] = useSearchParams();
  const query = (searchParams.get('q') ?? '').trim();
  const [inputValue, setInputValue] = useState(query);

  useEffect(() => setInputValue(query), [query]);

  useEffect(() => {
    const timeout = window.setTimeout(() => {
      const nextQuery = inputValue.trim();
      if (nextQuery === query) return;
      setSearchParams(nextQuery ? { q: nextQuery } : {}, { replace: true });
    }, 300);

    return () => window.clearTimeout(timeout);
  }, [inputValue, query, setSearchParams]);

  return { inputValue, setInputValue, query };
}

import { useEffect, useState } from 'react';

const mediaQuery = '(prefers-reduced-motion: reduce)';

export function useReducedMotion(): boolean {
  const [reducedMotion, setReducedMotion] = useState(
    () => window.matchMedia(mediaQuery).matches,
  );

  useEffect(() => {
    const query = window.matchMedia(mediaQuery);
    const updatePreference = () => setReducedMotion(query.matches);
    query.addEventListener('change', updatePreference);
    return () => query.removeEventListener('change', updatePreference);
  }, []);

  return reducedMotion;
}

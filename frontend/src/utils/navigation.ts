export function getNextPath(search: string): string {
  const next = new URLSearchParams(search).get('next');
  if (!next || !next.startsWith('/')) return '/account';

  try {
    const url = new URL(next, window.location.origin);
    if (url.origin !== window.location.origin || next.startsWith('//')) return '/account';
    return `${url.pathname}${url.search}${url.hash}`;
  } catch {
    return '/account';
  }
}

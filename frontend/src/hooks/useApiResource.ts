import { useCallback, useEffect, useState } from 'react';

export type ResourceState<T> =
  | { status: 'idle'; data: null }
  | { status: 'loading'; data: null }
  | { status: 'success'; data: T }
  | { status: 'error'; data: null };

export function useApiResource<T>(
  request: (signal: AbortSignal) => Promise<T>,
  enabled = true,
) {
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<ResourceState<T>>(
    enabled ? { status: 'loading', data: null } : { status: 'idle', data: null },
  );

  useEffect(() => {
    if (!enabled) {
      setState({ status: 'idle', data: null });
      return;
    }

    const controller = new AbortController();
    setState({ status: 'loading', data: null });

    request(controller.signal)
      .then((data) => setState({ status: 'success', data }))
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === 'AbortError') return;
        setState({ status: 'error', data: null });
      });

    return () => controller.abort();
  }, [enabled, request, attempt]);

  const retry = useCallback(() => setAttempt((value) => value + 1), []);

  return { state, retry };
}

import type { ReactNode } from 'react';
import type { ResourceState } from '../hooks/useApiResource';

type ResourceStateProps<T> = {
  state: ResourceState<T>;
  loadingText: string;
  emptyText: string;
  errorText: string;
  isEmpty: (data: T) => boolean;
  onRetry: () => void;
  children: (data: T) => ReactNode;
};

export function ResourceState<T>({
  state,
  loadingText,
  emptyText,
  errorText,
  isEmpty,
  onRetry,
  children,
}: ResourceStateProps<T>) {
  if (state.status === 'idle') return null;

  if (state.status === 'loading') {
    return (
      <div className="request-state" role="status">
        {loadingText}
      </div>
    );
  }

  if (state.status === 'error') {
    return (
      <div className="request-state request-error" role="alert">
        <p>{errorText}</p>
        <button className="button button-secondary" type="button" onClick={onRetry}>
          Повторить
        </button>
      </div>
    );
  }

  if (isEmpty(state.data)) {
    return <div className="request-state">{emptyText}</div>;
  }

  return children(state.data);
}

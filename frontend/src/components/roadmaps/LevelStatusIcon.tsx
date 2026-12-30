import type { BeatStatus } from '../../api';

type LevelStatusIconProps = {
  status: BeatStatus | 'neutral';
};

export function LevelStatusIcon({ status }: LevelStatusIconProps) {
  if (status === 'passed') {
    return (
      <svg className="level-status-icon" viewBox="0 0 20 20" aria-hidden="true">
        <path d="m4 10 4 4 8-9" fill="none" stroke="currentColor" strokeWidth="1.8" />
      </svg>
    );
  }

  if (status === 'locked') {
    return (
      <svg className="level-status-icon" viewBox="0 0 20 20" aria-hidden="true">
        <rect x="4" y="8" width="12" height="9" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path d="M7 8V6a3 3 0 0 1 6 0v2" fill="none" stroke="currentColor" strokeWidth="1.5" />
      </svg>
    );
  }

  return null;
}

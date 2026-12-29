import { useEffect, useState } from 'react';
import { useReducedMotion } from '../hooks/useReducedMotion';

const introSeenKey = 'platform-intro-seen';

function shouldShowIntro(): boolean {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return false;

  try {
    return sessionStorage.getItem(introSeenKey) !== 'true';
  } catch {
    return true;
  }
}

export function IntroScreen() {
  const reducedMotion = useReducedMotion();
  const [visible, setVisible] = useState(shouldShowIntro);

  useEffect(() => {
    if (reducedMotion) {
      setVisible(false);
      return;
    }

    if (!visible) return;

    try {
      sessionStorage.setItem(introSeenKey, 'true');
    } catch {
    }

    const timeout = window.setTimeout(() => setVisible(false), 2050);
    return () => window.clearTimeout(timeout);
  }, [reducedMotion, visible]);

  if (!visible) return null;

  return (
    <div className="intro-screen" aria-hidden="true">
      <span>платформа</span>
    </div>
  );
}

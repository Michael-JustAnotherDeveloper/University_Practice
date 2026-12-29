import { useEffect, useRef, useState } from 'react';
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom';
import { getPublicProfile } from '../api';
import type { UserProfile } from '../api';

type ProfileState =
  | { status: 'loading'; profile: null }
  | { status: 'success'; profile: UserProfile }
  | { status: 'error'; profile: null };

const navigation = [
  { to: '/articles', label: 'Статьи' },
  { to: '/roadmaps', label: 'Маршруты' },
  { to: '/rating', label: 'Рейтинг' },
  { to: '/about', label: 'О проекте' },
];

function formatPoints(value: number): string {
  const absoluteValue = Math.abs(value);
  const lastTwoDigits = absoluteValue % 100;
  const lastDigit = absoluteValue % 10;
  let unit = 'очков';

  if (lastTwoDigits < 11 || lastTwoDigits > 14) {
    if (lastDigit === 1) unit = 'очко';
    if (lastDigit >= 2 && lastDigit <= 4) unit = 'очка';
  }

  return `${value} ${unit}`;
}

function navLinkClass({ isActive }: { isActive: boolean }): string {
  return isActive ? 'navigation-link active' : 'navigation-link';
}

export function AppLayout() {
  const location = useLocation();
  const menuButtonRef = useRef<HTMLButtonElement>(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const [profileAttempt, setProfileAttempt] = useState(0);
  const [profileState, setProfileState] = useState<ProfileState>({
    status: 'loading',
    profile: null,
  });

  useEffect(() => {
    setMenuOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    if (!menuOpen) return;

    const closeOnEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setMenuOpen(false);
        menuButtonRef.current?.focus();
      }
    };

    document.addEventListener('keydown', closeOnEscape);
    return () => document.removeEventListener('keydown', closeOnEscape);
  }, [menuOpen]);

  useEffect(() => {
    const controller = new AbortController();
    setProfileState({ status: 'loading', profile: null });

    getPublicProfile(controller.signal)
      .then((profile) => setProfileState({ status: 'success', profile }))
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === 'AbortError') return;
        setProfileState({ status: 'error', profile: null });
      });

    return () => controller.abort();
  }, [profileAttempt]);

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="header-inner">
          <Link className="brand" to="/" aria-label="Платформа — на главную">
            Платформа
          </Link>
          <button
            ref={menuButtonRef}
            className="menu-toggle"
            type="button"
            aria-expanded={menuOpen}
            aria-controls="primary-navigation"
            onClick={() => setMenuOpen((open) => !open)}
          >
            {menuOpen ? 'Закрыть' : 'Меню'}
          </button>
          <nav
            id="primary-navigation"
            className={menuOpen ? 'site-navigation is-open' : 'site-navigation'}
            aria-label="Основная навигация"
          >
            <ul className="navigation-list">
              {navigation.map((item) => (
                <li key={item.to}>
                  <NavLink className={navLinkClass} to={item.to}>
                    {item.label}
                  </NavLink>
                </li>
              ))}
              <li className="profile-navigation-item">
                {profileState.status === 'loading' ? (
                  <span className="nav-status" role="status">
                    Загрузка профиля…
                  </span>
                ) : null}
                {profileState.status === 'error' ? (
                  <span className="nav-error">
                    <span role="alert">Ошибка профиля</span>
                    <button
                      className="retry-button"
                      type="button"
                      onClick={() => setProfileAttempt((attempt) => attempt + 1)}
                    >
                      Повторить
                    </button>
                  </span>
                ) : null}
                {profileState.status === 'success' && !profileState.profile.authorized ? (
                  <NavLink className={navLinkClass} to="/login">
                    Вход
                  </NavLink>
                ) : null}
                {profileState.status === 'success' && profileState.profile.authorized ? (
                  <NavLink className={navLinkClass} to="/account">
                    <span>{profileState.profile.login}</span>
                    <span className="profile-points">
                      {formatPoints(profileState.profile.exp_points)}
                    </span>
                  </NavLink>
                ) : null}
              </li>
            </ul>
          </nav>
        </div>
      </header>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}

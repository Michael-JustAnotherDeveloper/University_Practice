import { useCallback, useState } from 'react';
import type { FormEvent } from 'react';
import { Navigate } from 'react-router-dom';
import { ApiError, deleteAccount, getPublicProfile, logout } from '../api';
import { ResourceState } from '../components/ResourceState';
import { useApiResource } from '../hooks/useApiResource';
import { formatPoints } from '../utils/formatPoints';

function deletionError(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 401) return 'Неверный пароль. Аккаунт не удалён.';
    if (error.status === 404) return 'Пользователь не найден. Обновите страницу и попробуйте ещё раз.';
    if (error.status === 409) return 'Подтвердите удаление аккаунта.';
    if (error.status === 422) return 'Пароль должен содержать от 5 до 32 символов.';
  }
  return 'Не удалось удалить аккаунт. Проверьте соединение и нажмите «Повторить».';
}

export function AccountPage() {
  const request = useCallback((signal: AbortSignal) => getPublicProfile(signal), []);
  const { state, retry } = useApiResource(request);
  const [logoutBusy, setLogoutBusy] = useState(false);
  const [logoutError, setLogoutError] = useState(false);
  const [password, setPassword] = useState('');
  const [confirmed, setConfirmed] = useState(false);
  const [deletionBusy, setDeletionBusy] = useState(false);
  const [deletionErrorText, setDeletionErrorText] = useState('');
  const [deletionRequestFailed, setDeletionRequestFailed] = useState(false);

  const performLogout = async () => {
    setLogoutBusy(true);
    setLogoutError(false);
    try {
      await logout();
      window.location.assign('/');
    } catch {
      setLogoutError(true);
    } finally {
      setLogoutBusy(false);
    }
  };

  if (state.status === 'success' && !state.data.authorized) {
    return <Navigate to="/login?next=%2Faccount" replace />;
  }

  return (
    <section className="page account-page" aria-labelledby="account-title">
      <p className="eyebrow">Аккаунт</p>
      <h1 id="account-title">Личный кабинет</h1>
      <p className="page-description">Данные профиля и управление аккаунтом.</p>
      <ResourceState
        state={state}
        loadingText="Загружаем профиль…"
        emptyText="Профиль недоступен."
        errorText="Не удалось загрузить профиль."
        isEmpty={() => false}
        onRetry={retry}
      >
        {(profile) => {
          if (!profile.authorized) return null;
          const createdAt = new Intl.DateTimeFormat('ru-RU', {
            dateStyle: 'long',
            timeStyle: 'short',
          }).format(new Date(profile.created_at));

          const performDelete = async () => {
            setDeletionErrorText('');
            setDeletionRequestFailed(false);
            if (password.length < 5 || password.length > 32) {
              setDeletionErrorText('Пароль должен содержать от 5 до 32 символов.');
              return;
            }
            if (!confirmed) {
              setDeletionErrorText('Подтвердите, что вы хотите удалить аккаунт и прогресс.');
              return;
            }

            setDeletionBusy(true);
            try {
              await deleteAccount({
                login: profile.login,
                password,
                confirm_msg: 'banana',
              });
              window.location.assign('/');
            } catch (requestError) {
              setDeletionRequestFailed(true);
              setDeletionErrorText(deletionError(requestError));
            } finally {
              setDeletionBusy(false);
            }
          };

          const submitDelete = (event: FormEvent<HTMLFormElement>) => {
            event.preventDefault();
            void performDelete();
          };

          return (
            <div className="account-content">
              <dl className="profile-details">
                <div>
                  <dt>Логин</dt>
                  <dd>{profile.login}</dd>
                </div>
                <div>
                  <dt>Очки опыта</dt>
                  <dd>{formatPoints(profile.exp_points)}</dd>
                </div>
                <div>
                  <dt>Дата регистрации</dt>
                  <dd>{createdAt}</dd>
                </div>
              </dl>
              <div className="account-actions">
                <button
                  className="button button-secondary"
                  type="button"
                  disabled={logoutBusy}
                  onClick={() => void performLogout()}
                >
                  {logoutBusy ? 'Выходим…' : 'Выйти'}
                </button>
              </div>
              {logoutError ? (
                <div className="form-error action-error" role="alert">
                  <p>Не удалось выйти из аккаунта.</p>
                  <button className="button button-secondary" type="button" onClick={() => void performLogout()}>
                    Повторить
                  </button>
                </div>
              ) : null}
              <section className="delete-account" aria-labelledby="delete-account-title">
                <h2 id="delete-account-title">Удаление аккаунта</h2>
                <p>Аккаунт и его прогресс будут удалены. Это действие нельзя отменить.</p>
                <form className="auth-form" onSubmit={submitDelete} noValidate>
                  {deletionErrorText ? (
                    <div className="form-error" role="alert">
                      <p>{deletionErrorText}</p>
                      {deletionRequestFailed ? (
                        <button className="button button-secondary" type="button" onClick={() => void performDelete()}>
                          Повторить
                        </button>
                      ) : null}
                    </div>
                  ) : null}
                  <div className="checkbox-field">
                    <label>
                      <input
                        type="checkbox"
                        checked={confirmed}
                        onChange={(event) => setConfirmed(event.target.checked)}
                      />
                      <span>Я подтверждаю удаление аккаунта и прогресса.</span>
                    </label>
                  </div>
                  <div className="form-field">
                    <label htmlFor="delete-password">Пароль для подтверждения</label>
                    <input
                      id="delete-password"
                      type="password"
                      autoComplete="current-password"
                      value={password}
                      minLength={5}
                      maxLength={32}
                      required
                      onChange={(event) => setPassword(event.target.value)}
                    />
                  </div>
                  <button className="button button-secondary" type="submit" disabled={deletionBusy}>
                    {deletionBusy ? 'Удаляем…' : 'Удалить аккаунт'}
                  </button>
                </form>
              </section>
            </div>
          );
        }}
      </ResourceState>
    </section>
  );
}

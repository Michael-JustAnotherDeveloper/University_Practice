import { useState } from 'react';
import type { FormEvent } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { ApiError, signIn } from '../api';
import { AuthShell } from '../components/account/AuthShell';
import { getNextPath } from '../utils/navigation';

function loginError(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 401) return 'Неверный пароль. Проверьте пароль и попробуйте ещё раз.';
    if (error.status === 404) return 'Пользователь с таким логином не найден.';
    if (error.status === 422) return 'Проверьте логин и пароль: допустимо от 5 до 32 символов.';
  }
  return 'Не удалось войти. Проверьте соединение и повторите попытку.';
}

export function LoginPage() {
  const location = useLocation();
  const nextPath = getNextPath(location.search);
  const [login, setLogin] = useState('');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError('');
    const normalizedLogin = login.trim();

    if (normalizedLogin.length < 5 || normalizedLogin.length > 32) {
      setError('Логин должен содержать от 5 до 32 символов.');
      return;
    }
    if (password.length < 5 || password.length > 32) {
      setError('Пароль должен содержать от 5 до 32 символов.');
      return;
    }

    setBusy(true);
    try {
      await signIn({ login: normalizedLogin, password });
      window.location.assign(nextPath);
    } catch (requestError) {
      setError(loginError(requestError));
    } finally {
      setBusy(false);
    }
  };

  return (
    <AuthShell title="Вход" description="Войдите, чтобы продолжить обучение и сохранять прогресс.">
      <form className="auth-form" onSubmit={submit} noValidate>
        {error ? <div className="form-error" role="alert">{error}</div> : null}
        <div className="form-field">
          <label htmlFor="login">Логин</label>
          <input
            id="login"
            name="login"
            autoComplete="username"
            value={login}
            minLength={5}
            maxLength={32}
            required
            onChange={(event) => setLogin(event.target.value)}
          />
        </div>
        <div className="form-field">
          <label htmlFor="password">Пароль</label>
          <input
            id="password"
            name="password"
            type="password"
            autoComplete="current-password"
            value={password}
            minLength={5}
            maxLength={32}
            required
            onChange={(event) => setPassword(event.target.value)}
          />
        </div>
        <button className="button button-primary auth-submit" type="submit" disabled={busy}>
          {busy ? 'Входим…' : 'Войти'}
        </button>
      </form>
      <p className="auth-switch">
        Нет аккаунта?{' '}
        <Link to={`/signup?next=${encodeURIComponent(nextPath)}`}>Зарегистрироваться</Link>
      </p>
    </AuthShell>
  );
}

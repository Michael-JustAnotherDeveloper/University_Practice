import { useState } from 'react';
import type { FormEvent } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { ApiError, signUp } from '../api';
import { AuthShell } from '../components/account/AuthShell';
import { getNextPath } from '../utils/navigation';

function signupError(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 409) {
      if (error.message === 'Confirm password mismatch') return 'Пароли не совпадают.';
      if (error.message === 'user already exists') return 'Этот логин уже занят. Выберите другой.';
    }
    if (error.status === 422) {
      if (error.message === 'whitespaces in password') return 'Пароль не должен содержать пробелы.';
      return 'Проверьте поля: логин и пароль — от 5 до 32 символов, возраст — от 1 до 99.';
    }
  }
  return 'Не удалось создать аккаунт. Проверьте соединение и повторите попытку.';
}

export function SignupPage() {
  const location = useLocation();
  const nextPath = getNextPath(location.search);
  const [login, setLogin] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [age, setAge] = useState('');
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
    if (/\s/.test(password)) {
      setError('Пароль не должен содержать пробелы.');
      return;
    }
    if (password !== confirmPassword) {
      setError('Пароли не совпадают.');
      return;
    }
    const numericAge = age ? Number(age) : null;
    if (numericAge !== null && (!Number.isInteger(numericAge) || numericAge < 1 || numericAge > 99)) {
      setError('Возраст должен быть целым числом от 1 до 99.');
      return;
    }

    setBusy(true);
    try {
      await signUp({
        login: normalizedLogin,
        password,
        confirm_password: confirmPassword,
        age: numericAge,
      });
      window.location.assign(nextPath);
    } catch (requestError) {
      setError(signupError(requestError));
    } finally {
      setBusy(false);
    }
  };

  return (
    <AuthShell title="Регистрация" description="Создайте аккаунт, чтобы сохранять прогресс и получать очки.">
      <form className="auth-form" onSubmit={submit} noValidate>
        {error ? <div className="form-error" role="alert">{error}</div> : null}
        <div className="form-field">
          <label htmlFor="signup-login">Логин</label>
          <input
            id="signup-login"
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
          <label htmlFor="signup-password">Пароль</label>
          <input
            id="signup-password"
            name="password"
            type="password"
            autoComplete="new-password"
            value={password}
            minLength={5}
            maxLength={32}
            required
            onChange={(event) => setPassword(event.target.value)}
          />
        </div>
        <div className="form-field">
          <label htmlFor="confirm-password">Повторите пароль</label>
          <input
            id="confirm-password"
            name="confirm_password"
            type="password"
            autoComplete="new-password"
            value={confirmPassword}
            minLength={5}
            maxLength={32}
            required
            onChange={(event) => setConfirmPassword(event.target.value)}
          />
        </div>
        <div className="form-field">
          <label htmlFor="age">Возраст, необязательно</label>
          <input
            id="age"
            name="age"
            type="number"
            inputMode="numeric"
            min={1}
            max={99}
            step={1}
            value={age}
            onChange={(event) => setAge(event.target.value)}
          />
        </div>
        <button className="button button-primary auth-submit" type="submit" disabled={busy}>
          {busy ? 'Создаём аккаунт…' : 'Зарегистрироваться'}
        </button>
      </form>
      <p className="auth-switch">
        Уже есть аккаунт?{' '}
        <Link to={`/login?next=${encodeURIComponent(nextPath)}`}>Войти</Link>
      </p>
    </AuthShell>
  );
}

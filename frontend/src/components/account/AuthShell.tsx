import type { ReactNode } from 'react';

type AuthShellProps = {
  title: string;
  description: string;
  children: ReactNode;
};

export function AuthShell({ title, description, children }: AuthShellProps) {
  return (
    <section className="auth-page" aria-labelledby="auth-title">
      <div className="auth-panel">
        <p className="eyebrow">Аккаунт</p>
        <h1 id="auth-title">{title}</h1>
        <p className="page-description">{description}</p>
        {children}
      </div>
    </section>
  );
}

import { Link } from 'react-router-dom';

type PlaceholderPageProps = {
  title: string;
  section: string;
  detail?: string;
};

export function PlaceholderPage({ title, section, detail }: PlaceholderPageProps) {
  return (
    <section className="page" aria-labelledby="page-title">
      <p className="eyebrow">{section}</p>
      <h1 id="page-title">{title}</h1>
      {detail ? <p className="route-detail">{detail}</p> : null}
      <p className="page-description">
        Каркас раздела готов. Содержимое будет добавлено на следующих этапах.
      </p>
    </section>
  );
}

export function NotFoundPage() {
  return (
    <section className="page not-found-page" aria-labelledby="not-found-title">
      <p className="not-found-code" aria-hidden="true">404</p>
      <p className="eyebrow">Ошибка 404</p>
      <h1 id="not-found-title">Страница не найдена</h1>
      <p className="page-description">
        Проверьте адрес, вернитесь на главную или продолжите обучение по карте маршрутов.
      </p>
      <div className="page-actions">
        <Link className="button button-primary" to="/">На главную</Link>
        <Link className="button button-secondary" to="/roadmaps">Открыть карту</Link>
      </div>
    </section>
  );
}

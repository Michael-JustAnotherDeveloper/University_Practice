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
    <section className="page" aria-labelledby="not-found-title">
      <p className="eyebrow">Ошибка 404</p>
      <h1 id="not-found-title">Страница не найдена</h1>
      <p className="page-description">
        Проверьте адрес или вернитесь на главную страницу.
      </p>
      <div className="page-actions">
        <Link className="button button-primary" to="/">
          На главную
        </Link>
      </div>
    </section>
  );
}

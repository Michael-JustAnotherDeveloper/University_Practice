import { Link } from 'react-router-dom';

export function HomePage() {
  return (
    <section className="page home-page" aria-labelledby="home-title">
      <p className="eyebrow">Университет · Обучение</p>
      <h1 id="home-title">Обучающая платформа университета</h1>
      <p className="page-description">
        Статьи, учебные маршруты и рейтинг успехов — в одном месте.
      </p>
      <div className="page-actions">
        <Link className="button button-primary" to="/articles">
          Перейти к статьям
        </Link>
        <Link className="button button-secondary" to="/roadmaps">
          Открыть маршруты
        </Link>
      </div>
    </section>
  );
}

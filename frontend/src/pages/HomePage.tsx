import { Link } from 'react-router-dom';
import { IntroScreen } from '../components/IntroScreen';
import { RibbonBackground } from '../components/RibbonBackground';
import { LatestArticles } from '../components/home/LatestArticles';
import { RatingList } from '../components/home/RatingList';
import { RoadmapList } from '../components/home/RoadmapList';
import { SearchArticles } from '../components/home/SearchArticles';

export function HomePage() {
  return (
    <>
      <IntroScreen />
      <section className="home-hero" aria-labelledby="home-title">
        <RibbonBackground />
        <div className="hero-veil" aria-hidden="true" />
        <div className="hero-content">
          <p className="hero-meta">Университет · Обучение</p>
          <h1 id="home-title">Обучающая платформа университета</h1>
          <p className="hero-description">
            Статьи, учебные маршруты и рейтинг успехов — в одном месте.
          </p>
          <div className="page-actions">
            <Link className="button button-primary" to="/roadmaps">
              Roadmap
            </Link>
            <Link className="button button-secondary" to="/articles">
              Статьи
            </Link>
          </div>
        </div>
      </section>
      <SearchArticles />
      <LatestArticles />
      <RoadmapList />
      <RatingList />
      <footer className="home-footer">
        <div className="footer-inner">
          <div>
            <Link className="brand" to="/" aria-label="Платформа — на главную">
              Платформа
            </Link>
            <p>Обучающая платформа университета</p>
          </div>
          <nav className="footer-navigation" aria-label="Нижняя навигация">
            <Link to="/articles">Статьи</Link>
            <Link to="/roadmaps">Roadmap</Link>
            <Link to="/rating">Рейтинг</Link>
            <Link to="/about">О проекте</Link>
          </nav>
          <p className="footer-meta">Учебные материалы · Маршруты · Достижения</p>
        </div>
      </footer>
    </>
  );
}

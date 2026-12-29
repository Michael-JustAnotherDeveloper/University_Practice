import { Route, Routes } from 'react-router-dom';
import { AppLayout } from './components/AppLayout';
import { NotFoundPage, PlaceholderPage } from './components/Page';
import { HomePage } from './pages/HomePage';
import { LoginPage } from './pages/LoginPage';
import { SignupPage } from './pages/SignupPage';
import { AccountPage } from './pages/AccountPage';
import { ArticlesPage } from './pages/ArticlesPage';
import { ArticlePage } from './pages/ArticlePage';
import { RouteParameterPage } from './pages/RouteParameterPage';

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<HomePage />} />
        <Route path="articles" element={<ArticlesPage />} />
        <Route path="articles/:id" element={<ArticlePage />} />
        <Route path="roadmaps" element={<PlaceholderPage title="Учебные маршруты" section="Roadmap" />} />
        <Route path="roadmaps/:rid" element={<RouteParameterPage title="Учебный маршрут" parameter="rid" />} />
        <Route path="levels/:lid" element={<RouteParameterPage title="Уровень" parameter="lid" />} />
        <Route path="rating" element={<PlaceholderPage title="Рейтинг" section="Достижения" />} />
        <Route path="about" element={<PlaceholderPage title="О проекте" section="Платформа" />} />
        <Route path="login" element={<LoginPage />} />
        <Route path="signup" element={<SignupPage />} />
        <Route path="account" element={<AccountPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

import { Route, Routes } from 'react-router-dom';
import { AppLayout } from './components/AppLayout';
import { NotFoundPage, PlaceholderPage } from './components/Page';
import { HomePage } from './pages/HomePage';
import { RouteParameterPage } from './pages/RouteParameterPage';

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<HomePage />} />
        <Route path="articles" element={<PlaceholderPage title="Статьи" section="Материалы" />} />
        <Route path="articles/:id" element={<RouteParameterPage title="Статья" parameter="id" />} />
        <Route path="roadmaps" element={<PlaceholderPage title="Учебные маршруты" section="Roadmap" />} />
        <Route path="roadmaps/:rid" element={<RouteParameterPage title="Учебный маршрут" parameter="rid" />} />
        <Route path="levels/:lid" element={<RouteParameterPage title="Уровень" parameter="lid" />} />
        <Route path="rating" element={<PlaceholderPage title="Рейтинг" section="Достижения" />} />
        <Route path="about" element={<PlaceholderPage title="О проекте" section="Платформа" />} />
        <Route path="login" element={<PlaceholderPage title="Вход" section="Аккаунт" />} />
        <Route path="signup" element={<PlaceholderPage title="Регистрация" section="Аккаунт" />} />
        <Route path="account" element={<PlaceholderPage title="Личный кабинет" section="Аккаунт" />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

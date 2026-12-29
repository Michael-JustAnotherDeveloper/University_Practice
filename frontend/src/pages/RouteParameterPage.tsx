import { useParams } from 'react-router-dom';
import { PlaceholderPage } from '../components/Page';

type RouteParameterPageProps = {
  title: string;
  parameter: 'id' | 'rid' | 'lid';
};

export function RouteParameterPage({ title, parameter }: RouteParameterPageProps) {
  const params = useParams();
  const value = params[parameter];

  return (
    <PlaceholderPage
      title={title}
      section="Параметр маршрута"
      detail={`${parameter}: ${value ?? 'не указан'}`}
    />
  );
}

import { useCallback, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ReactFlowProvider } from '@xyflow/react';
import { getPublicProfile, getRoadmapMap, getUserLevels } from '../api';
import type { BeatStatus, RoadmapMap, UserLevel } from '../api';
import { ResourceState } from '../components/ResourceState';
import { LevelStatusIcon } from '../components/roadmaps/LevelStatusIcon';
import { RoadmapFlow } from '../components/roadmaps/RoadmapFlow';
import type { RoadmapBranch } from '../components/roadmaps/RoadmapFlow';
import { compareDifficulty, difficultyLabels, statusLabels } from '../components/roadmaps/roadmapMeta';
import { useApiResource } from '../hooks/useApiResource';

type RoadmapsData = {
  map: RoadmapMap;
  userLevels: UserLevel[];
  authorized: boolean;
};

function RoadmapsContent() {
  const { rid } = useParams();
  const navigate = useNavigate();
  const [panelHint, setPanelHint] = useState<number | null>(null);
  const request = useCallback(async (signal: AbortSignal): Promise<RoadmapsData> => {
    const [map, profile] = await Promise.all([
      getRoadmapMap(signal),
      getPublicProfile(signal),
    ]);
    const userLevels = profile.authorized ? await getUserLevels(signal) : [];
    return { map, userLevels, authorized: profile.authorized };
  }, []);
  const { state, retry } = useApiResource(request);

  return (
    <section className="page roadmap-page" aria-labelledby="roadmaps-page-title">
      <div className="roadmap-page-heading">
        <p className="eyebrow">Roadmap</p>
        <h1 id="roadmaps-page-title">Карта обучения</h1>
        <p className="page-description">
          Независимые маршруты от простых к сложным. Выберите название ветки, чтобы открыть её уровни.
        </p>
      </div>
      <ResourceState
        state={state}
        loadingText="Загружаем карту обучения…"
        emptyText="Учебные маршруты пока не добавлены."
        errorText="Не удалось загрузить карту обучения."
        isEmpty={(data) => Object.keys(data.map).length === 0}
        onRetry={retry}
      >
        {(data) => {
          const roadmaps: RoadmapBranch[] = Object.entries(data.map)
            .map(([roadmapId, roadmap]) => ({
              ...roadmap,
              rid: Number(roadmapId),
              levels: [...roadmap.levels].sort((a, b) => a.level_num - b.level_num),
            }))
            .sort((a, b) => compareDifficulty(a.difficulty, b.difficulty) || a.rid - b.rid);
          const parsedRid = rid && /^\d+$/.test(rid) ? Number(rid) : null;
          const selectedRoadmap = roadmaps.find((roadmap) => roadmap.rid === parsedRid) ?? null;
          const statuses = new Map<number, BeatStatus>(
            data.userLevels.map((level) => [level.lid, level.beat_status]),
          );

          if (rid && !selectedRoadmap) {
            return (
              <div className="request-state request-error" role="alert">
                <p>Учебный маршрут не найден.</p>
                <Link className="button button-secondary" to="/roadmaps">Показать всю карту</Link>
              </div>
            );
          }

          const openPanelLevel = (lid: number, status: BeatStatus | 'neutral') => {
            if (status === 'locked') {
              setPanelHint((current) => current === lid ? null : lid);
              return;
            }
            const levelPath = `/levels/${lid}`;
            navigate(data.authorized ? levelPath : `/login?next=${encodeURIComponent(levelPath)}`);
          };

          return (
            <>
              {data.authorized ? (
                <ul className="map-legend" aria-label="Обозначения уровней">
                  {(['passed', 'unlocked', 'locked'] as const).map((status) => (
                    <li key={status}>
                      <LevelStatusIcon status={status} />
                      <span>{statusLabels[status]}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="map-access-note">Для прохождения уровней необходимо войти в аккаунт.</p>
              )}
              <div className={selectedRoadmap ? 'roadmap-workspace has-panel' : 'roadmap-workspace'}>
                <RoadmapFlow
                  roadmaps={roadmaps}
                  selectedRoadmap={selectedRoadmap}
                  statuses={statuses}
                  authorized={data.authorized}
                />
                {selectedRoadmap ? (
                  <aside className="roadmap-level-panel" aria-labelledby="selected-roadmap-title">
                    <div className="roadmap-panel-heading">
                      <div>
                        <p>{difficultyLabels[selectedRoadmap.difficulty] ?? selectedRoadmap.difficulty}</p>
                        <h2 id="selected-roadmap-title">{selectedRoadmap.name}</h2>
                      </div>
                      <Link className="roadmap-panel-close" to="/roadmaps">Закрыть</Link>
                    </div>
                    <ol className="roadmap-level-list">
                      {selectedRoadmap.levels.map((level) => {
                        const status = data.authorized ? statuses.get(level.lid) ?? 'locked' : 'neutral';
                        const hintId = `panel-level-hint-${level.lid}`;
                        return (
                          <li key={level.lid}>
                            <button
                              className={`panel-level-button status-${status}`}
                              type="button"
                              aria-describedby={panelHint === level.lid ? hintId : undefined}
                              onClick={() => openPanelLevel(level.lid, status)}
                            >
                              <span className="map-level-number">{String(level.level_num).padStart(2, '0')}</span>
                              <span className="map-level-copy">
                                <strong>{level.title}</strong>
                                <span>{status === 'neutral' ? 'Перейти к уровню' : statusLabels[status]}</span>
                              </span>
                              <LevelStatusIcon status={status} />
                            </button>
                            {panelHint === level.lid && status === 'locked' ? (
                              <p className="panel-lock-hint" id={hintId} role="tooltip">
                                Сначала пройдите предыдущий уровень этой ветки.
                              </p>
                            ) : null}
                          </li>
                        );
                      })}
                    </ol>
                  </aside>
                ) : null}
              </div>
            </>
          );
        }}
      </ResourceState>
    </section>
  );
}

export function RoadmapsPage() {
  return (
    <ReactFlowProvider>
      <RoadmapsContent />
    </ReactFlowProvider>
  );
}

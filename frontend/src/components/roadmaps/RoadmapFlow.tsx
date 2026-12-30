import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Background,
  BackgroundVariant,
  Handle,
  Panel,
  Position,
  ReactFlow,
  useReactFlow,
} from '@xyflow/react';
import type { Edge, Node, NodeProps } from '@xyflow/react';
import type { BeatStatus, LevelPreview, RoadmapPreview } from '../../api';
import { useReducedMotion } from '../../hooks/useReducedMotion';
import { LevelStatusIcon } from './LevelStatusIcon';
import { difficultyLabels, statusLabels } from './roadmapMeta';

export type RoadmapBranch = RoadmapPreview & {
  rid: number;
};

type RoadmapNodeData = {
  rid: number;
  name: string;
  difficulty: string;
  selected: boolean;
};

type LevelNodeData = {
  lid: number;
  levelNumber: number;
  title: string;
  status: BeatStatus | 'neutral';
  showHint: boolean;
  onOpen: () => void;
};

type RoadmapFlowNode = Node<RoadmapNodeData, 'roadmap'>;
type LevelFlowNode = Node<LevelNodeData, 'level'>;
type MapNode = RoadmapFlowNode | LevelFlowNode;

function RoadmapBranchNode({ data }: NodeProps<RoadmapFlowNode>) {
  return (
    <div className={data.selected ? 'roadmap-branch-node selected' : 'roadmap-branch-node'}>
      <Link to={`/roadmaps/${data.rid}`} aria-label={`${data.name}. Открыть список уровней`}>
        <strong>{data.name}</strong>
        <span>{difficultyLabels[data.difficulty] ?? data.difficulty}</span>
      </Link>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}

function LevelMapNode({ data, id }: NodeProps<LevelFlowNode>) {
  const hintId = `level-hint-${id}`;
  return (
    <div className="map-level-node">
      <Handle type="target" position={Position.Top} />
      <button
        className={`map-level-button status-${data.status}`}
        type="button"
        aria-describedby={data.showHint ? hintId : undefined}
        onClick={data.onOpen}
      >
        <span className="map-level-number">{String(data.levelNumber).padStart(2, '0')}</span>
        <span className="map-level-copy">
          <strong>{data.title}</strong>
          <span>{data.status === 'neutral' ? 'Перейти к уровню' : statusLabels[data.status]}</span>
        </span>
        <LevelStatusIcon status={data.status} />
      </button>
      {data.showHint ? (
        <span className="level-lock-tooltip" id={hintId} role="tooltip">
          Сначала пройдите предыдущий уровень этой ветки.
        </span>
      ) : null}
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}

const nodeTypes = {
  roadmap: RoadmapBranchNode,
  level: LevelMapNode,
};

type RoadmapFlowProps = {
  roadmaps: RoadmapBranch[];
  selectedRoadmap: RoadmapBranch | null;
  statuses: Map<number, BeatStatus>;
  authorized: boolean;
};

export function RoadmapFlow({
  roadmaps,
  selectedRoadmap,
  statuses,
  authorized,
}: RoadmapFlowProps) {
  const navigate = useNavigate();
  const { fitView } = useReactFlow();
  const reducedMotion = useReducedMotion();
  const [lockedHint, setLockedHint] = useState<number | null>(null);
  const selectedRid = selectedRoadmap?.rid ?? null;

  const openLevel = useCallback((level: LevelPreview, status: BeatStatus | 'neutral') => {
    if (status === 'locked') {
      setLockedHint((current) => current === level.lid ? null : level.lid);
      return;
    }

    setLockedHint(null);
    const levelPath = `/levels/${level.lid}`;
    navigate(authorized ? levelPath : `/login?next=${encodeURIComponent(levelPath)}`);
  }, [authorized, navigate]);

  const nodes = useMemo<MapNode[]>(() => roadmaps.flatMap((roadmap, roadmapIndex) => {
    const x = roadmapIndex * 340;
    const branchNode: RoadmapFlowNode = {
      id: `roadmap-${roadmap.rid}`,
      type: 'roadmap',
      position: { x, y: 0 },
      draggable: false,
      data: {
        rid: roadmap.rid,
        name: roadmap.name,
        difficulty: roadmap.difficulty,
        selected: selectedRid === roadmap.rid,
      },
    };
    const levelNodes = [...roadmap.levels]
      .sort((a, b) => a.level_num - b.level_num)
      .map<LevelFlowNode>((level, levelIndex) => {
        const status = authorized ? statuses.get(level.lid) ?? 'locked' : 'neutral';
        return {
          id: `level-${level.lid}`,
          type: 'level',
          position: { x, y: 132 + levelIndex * 128 },
          draggable: false,
          data: {
            lid: level.lid,
            levelNumber: level.level_num,
            title: level.title,
            status,
            showHint: lockedHint === level.lid,
            onOpen: () => openLevel(level, status),
          },
        };
      });
    return [branchNode, ...levelNodes];
  }), [authorized, lockedHint, openLevel, roadmaps, selectedRid, statuses]);

  const edges = useMemo<Edge[]>(() => roadmaps.flatMap((roadmap) => {
    const levels = [...roadmap.levels].sort((a, b) => a.level_num - b.level_num);
    const branchEdge: Edge = {
      id: `roadmap-${roadmap.rid}-start`,
      source: `roadmap-${roadmap.rid}`,
      target: levels.length ? `level-${levels[0].lid}` : '',
      type: 'straight',
    };
    const levelEdges = levels.slice(1).map<Edge>((level, index) => ({
      id: `level-${levels[index].lid}-${level.lid}`,
      source: `level-${levels[index].lid}`,
      target: `level-${level.lid}`,
      type: 'straight',
    }));
    return levels.length ? [branchEdge, ...levelEdges] : [];
  }), [roadmaps]);

  const fitBranch = useCallback(() => {
    const fitNodes = selectedRoadmap ? [
      { id: `roadmap-${selectedRoadmap.rid}` },
      ...selectedRoadmap.levels.slice(0, 4).map((level) => ({ id: `level-${level.lid}` })),
    ] : undefined;
    const frame = window.requestAnimationFrame(() => {
      void fitView({
        ...(fitNodes ? { nodes: fitNodes } : {}),
        padding: selectedRoadmap ? 0.16 : 0.1,
        maxZoom: 1,
        duration: reducedMotion ? 0 : 300,
      });
    });
    return frame;
  }, [fitView, reducedMotion, selectedRoadmap]);

  useEffect(() => {
    const frame = fitBranch();
    return () => window.cancelAnimationFrame(frame);
  }, [fitBranch]);

  const showAll = () => {
    setLockedHint(null);
    if (selectedRid !== null) {
      navigate('/roadmaps');
      return;
    }
    void fitView({ padding: 0.1, maxZoom: 1, duration: reducedMotion ? 0 : 300 });
  };

  return (
    <div className="roadmap-canvas" aria-label="Интерактивная карта учебных маршрутов">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.1, maxZoom: 1 }}
        minZoom={0.15}
        maxZoom={1.6}
        nodesDraggable={false}
        nodesConnectable={false}
        nodesFocusable={false}
        elementsSelectable
        edgesFocusable={false}
        panOnDrag
        zoomOnScroll
        zoomOnPinch
        deleteKeyCode={null}
        proOptions={{ hideAttribution: false }}
      >
        <Background color="#27272a" gap={24} size={1} variant={BackgroundVariant.Lines} />
        <Panel position="top-right">
          <button className="button button-secondary map-fit-button" type="button" onClick={showAll}>
            Показать всё
          </button>
        </Panel>
      </ReactFlow>
      <p className="map-gesture-hint">Перетаскивайте карту. Приближайте колесом или щипком.</p>
    </div>
  );
}

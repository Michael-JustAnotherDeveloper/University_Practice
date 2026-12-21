from dataclasses import dataclass
from typing import List, Dict

from repos.data_repo import ContentRepo


@dataclass(frozen=True)
class RoadmapDTO:
    id: int
    name: str
    difficulty: str


@dataclass(frozen=True)
class LevelDTO:
    level_id: int
    level_num: int
    description: str
    title: str
    task: str
    rid: int


@dataclass(frozen=True)
class LevelPreviewDTO:
    level_id: int
    level_num: int
    description: str
    title: str


@dataclass(frozen=True)
class RoadmapPreviewDTO:
    name: str
    difficulty: str
    levels: List[LevelPreviewDTO]


class PublicService:
    def __init__(self, cr: ContentRepo):
        self.cr = cr

    async def get_roadmaps(self) -> List[RoadmapDTO]:
        roadmap_list = await self.cr.get_roadmaps()
        return [
            RoadmapDTO(id=roadmap.id, name=roadmap.name, difficulty=roadmap.difficulty)
            for roadmap in roadmap_list
        ]

    async def get_levels_by_rid(self, rid: int) -> List[LevelDTO]:
        level_list = await self.cr.get_levels_by_roadmap(rid)
        return [
            LevelDTO(
                level_id=level.id,
                rid=level.rid,
                level_num=level.level_num,
                title=level.title,
                description=level.description,
                task=level.task,
            )
            for level in level_list
        ]

    async def get_full_roadmap(self) -> Dict[int, RoadmapPreviewDTO]:
        map_ = await self.cr.get_full_map()
        res = {}
        for roadmap_id in map_:
            map_prev = map_[roadmap_id]
            levels_dto_list = [
                LevelPreviewDTO(
                    level_id=level["level_id"],
                    level_num=level["level_num"],
                    description=level["description"],
                    title=level["title"],
                )
                for level in map_prev["levels"]
            ]

            res[roadmap_id] = RoadmapPreviewDTO(
                name=map_prev["roadmap_name"],
                difficulty=map_prev["difficulty"],
                levels=levels_dto_list,
            )
        return res

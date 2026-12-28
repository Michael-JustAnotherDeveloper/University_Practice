from dataclasses import dataclass
from typing import List, Dict

from repos.database import ContentRepo


@dataclass(frozen=True)
class RoadmapCardDTO:
    id: int
    name: str
    difficulty: str


@dataclass(frozen=True)
class LevelCardDTO:
    lid: int
    level_num: int
    title: str
    rid: int
    cost: int
    reward: int


@dataclass(frozen=True)
class LevelPreviewDTO:
    lid: int
    level_num: int
    title: str


@dataclass(frozen=True)
class RoadmapPreviewDTO:
    name: str
    difficulty: str
    levels: List[LevelPreviewDTO]


class PublicService:
    def __init__(self, cr: ContentRepo):
        self.cr = cr

    async def get_roadmaps(self) -> List[RoadmapCardDTO]:
        roadmap_list = await self.cr.get_roadmaps()
        return [
            RoadmapCardDTO(
                id=roadmap.id, name=roadmap.name, difficulty=roadmap.difficulty
            )
            for roadmap in roadmap_list
        ]

    async def get_levels_by_rid(self, rid: int) -> List[LevelCardDTO]:
        level_list = await self.cr.get_levels_by_roadmap(rid)
        return [
            LevelCardDTO(
                lid=level.id,
                rid=level.rid,
                level_num=level.level_num,
                title=level.title,
                cost=level.cost,
                reward=level.reward,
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
                    lid=level["level_id"],
                    level_num=level["level_num"],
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

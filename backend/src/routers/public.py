from fastapi import APIRouter, Request, status, Depends
from sqlalchemy.ext.asyncio import async_sessionmaker
from typing import List, Dict

from services.public import PublicService
from repos.data_repo import ContentRepo
from domain.domain import RoadmapSchema, LevelSchema, RoadmapPreviewSchema, LevelPreviewSchema

router = APIRouter(prefix="/api/public")


def get_session_maker(request: Request) -> async_sessionmaker:
    return request.app.state.session_maker


async def get_content_service(request: Request) -> PublicService:
    session_maker = get_session_maker(request)
    async with session_maker() as session:
        cr = ContentRepo(session)
        return PublicService(cr)


@router.get("/account_status")
async def account_status():
    pass


@router.get("/roadmaps", status_code=status.HTTP_200_OK)
async def roadmaps(
    ps: PublicService = Depends(get_content_service),
) -> List[RoadmapSchema]:
    return [
        RoadmapSchema(rid=dto.id, name=dto.name, difficulty=dto.difficulty)
        for dto in await ps.get_roadmaps()
    ]


@router.get("/levels", status_code=status.HTTP_200_OK)
async def levels_by_roadmap(
    rid: int, ps: PublicService = Depends(get_content_service)
) -> List[LevelSchema]:
    return [
        LevelSchema(
            rid=dto.rid,
            lid=dto.level_id,
            level_num=dto.level_num,
            title=dto.title,
            task=dto.task,
            description=dto.description,
        )
        for dto in await ps.get_levels_by_rid(rid)
    ]


@router.get("/show_map", status_code=status.HTTP_200_OK)
async def show_map(ps: PublicService = Depends(get_content_service)) -> Dict[int, RoadmapPreviewSchema]:
    return {
        roadmap_id: RoadmapPreviewSchema(
            name=roadmap.name,
            difficulty=roadmap.difficulty,
            levels=[
                LevelPreviewSchema(
                    lid=level.level_id,
                    level_num=level.level_num,
                    description=level.description,
                    title=level.title,
                )
                for level in roadmap.levels
            ],
        )
        for roadmap_id, roadmap in await ps.get_full_roadmap()
    }


@router.get("/about", status_code=status.HTTP_200_OK)
def about():
    return {
        "developer": "Michael-JustAnotherDeveloper",
        "feedback": "https://",
        "license": "MIT",
    }

"""API methods which no require authorization"""

from fastapi import APIRouter, Request, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import async_sessionmaker
from typing import List, Dict
from collections.abc import AsyncGenerator
import aioboto3

from services.public import PublicService
from services.articles import ArticleService
from repos.database import ContentRepo, ArticleRepo
from repos.blob import S3Client
from errors.custom_errors import ArticleNotFound, InvalidJWT
from config.config import S3Config
from domain.domain import (
    RoadmapCardSchema,
    LevelCardSchema,
    RoadmapPreviewSchema,
    LevelPreviewSchema,
    ArticleCardSchema,
    ArticleSchema,
)

router = APIRouter(prefix="/api/public")


def get_session_maker(request: Request) -> async_sessionmaker:
    return request.app.state.session_maker


def get_s3_session(request: Request) -> aioboto3.Session:
    return request.app.state.s3_session


async def get_content_service(request: Request) -> AsyncGenerator[PublicService, None]:
    session_maker = get_session_maker(request)
    async with session_maker() as session:
        cr = ContentRepo(session)
        yield PublicService(cr)


async def get_article_service(request: Request) -> AsyncGenerator[ArticleService, None]:
    session_maker = get_session_maker(request)
    async with session_maker() as session:
        ar = ArticleRepo(session)
        s3c = S3Client(get_s3_session(request), S3Config())
        yield ArticleService(ar=ar, s3c=s3c)


@router.get("/account_status", status_code=status.HTTP_200_OK)
async def account_status(request: Request) -> Dict[str, bool]:
    token = request.cookies.get("access_token")
    authorized = False
    if token:
        try:
            authorized = request.app.state.jwt_repo.check_relevance(token)
        except InvalidJWT:
            authorized = False
    return {"authorized": authorized}


@router.get("/roadmaps", status_code=status.HTTP_200_OK)
async def roadmaps(
    ps: PublicService = Depends(get_content_service),
) -> List[RoadmapCardSchema]:
    return [
        RoadmapCardSchema(rid=dto.id, name=dto.name, difficulty=dto.difficulty)
        for dto in await ps.get_roadmaps()
    ]


@router.get("/levels", status_code=status.HTTP_200_OK)
async def levels_by_roadmap(
    rid: int, ps: PublicService = Depends(get_content_service)
) -> List[LevelCardSchema]:
    return [
        LevelCardSchema.model_validate(dto)
        for dto in await ps.get_levels_by_rid(rid)
    ]


@router.get("/show_map", status_code=status.HTTP_200_OK)
async def show_map(
    ps: PublicService = Depends(get_content_service),
) -> Dict[int, RoadmapPreviewSchema]:
    return {
        roadmap_id: RoadmapPreviewSchema(
            name=roadmap.name,
            difficulty=roadmap.difficulty,
            levels=[
                LevelPreviewSchema.model_validate(level)
                for level in roadmap.levels
            ],
        )
        for roadmap_id, roadmap in (await ps.get_full_roadmap()).items()
    }


@router.get("/latest_article_cards", status_code=status.HTTP_200_OK)
async def latest_article_cards(
    ars: ArticleService = Depends(get_article_service),
) -> List[ArticleCardSchema]:
    return [
        ArticleCardSchema.model_validate(card)
        for card in await ars.get_latest_article_cards()
    ]


@router.get("/search_articles", status_code=status.HTTP_200_OK)
async def search_articles(
    q: str,
    ars: ArticleService = Depends(get_article_service),
) -> List[ArticleCardSchema]:
    return [
        ArticleCardSchema.model_validate(card)
        for card in await ars.search_by_pattern(q)
    ]


@router.get("/read_article", status_code=status.HTTP_200_OK)
async def read_article(
    id: int, ars: ArticleService = Depends(get_article_service)
) -> ArticleSchema:
    try:
        article = await ars.get_article(id)
        return ArticleSchema.model_validate(article)
    except ArticleNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND) from None


@router.get("/about", status_code=status.HTTP_200_OK)
def about():
    return {
        "developer": "Michael-JustAnotherDeveloper",
        "feedback": "https://github.com/Michael-JustAnotherDeveloper",
        "license": "MIT",
    }

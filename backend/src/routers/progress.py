from fastapi import APIRouter, Request, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import async_sessionmaker
from collections.abc import AsyncGenerator

from repos.database import ContentRepo, UserProgressRepo
from repos.cookie import JWTRepo
from services.user_progress import UserProgressService
from domain.domain import (
    LevelSchema,
    IsCorrectAnsSchema,
    AnswerRequest,
    BuyLevelRequest,
    BuyLevelSchema,
    UserLevelStatusSchema,
)
from errors.custom_errors import (
    InvalidJWT,
    LevelNotFound,
    LevelNotAvailable,
    NotEnoughExpPoints,
)

router = APIRouter(prefix="/api/progress")


def get_session_maker(request: Request) -> async_sessionmaker:
    return request.app.state.session_maker


def get_jwt_repo(request: Request) -> JWTRepo:
    return request.app.state.jwt_repo


async def get_user_progress_service(
    request: Request,
) -> AsyncGenerator[UserProgressService, None]:
    session_maker = get_session_maker(request)
    async with session_maker() as session:
        cr = ContentRepo(session)
        upr = UserProgressRepo(session)
        yield UserProgressService(upr=upr, cr=cr)


def raise_for_unauthorized(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    jwt_repo = get_jwt_repo(request)
    try:
        authorized = jwt_repo.check_relevance(token)
    except InvalidJWT:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    if not authorized:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)


@router.get("/level", status_code=status.HTTP_200_OK)
async def level(
    lid: int,
    request: Request,
    ups: UserProgressService = Depends(get_user_progress_service),
) -> LevelSchema:
    raise_for_unauthorized(request)
    try:
        level_dto = await ups.get_level(lid)
    except LevelNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND) from None
    return LevelSchema.model_validate(level_dto)


@router.post("/check_solution", status_code=status.HTTP_200_OK)
async def check_solution(
    schema: AnswerRequest,
    request: Request,
    ups: UserProgressService = Depends(get_user_progress_service),
) -> IsCorrectAnsSchema:
    raise_for_unauthorized(request)

    token = request.cookies["access_token"]
    jwt_repo = get_jwt_repo(request)
    data = jwt_repo.decode_jwt(token)

    try:
        sol_response = await ups.check_solution(data["id"], schema.lid, schema.answer)
    except LevelNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND) from None
    except LevelNotAvailable:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="level is not available to pass",
        ) from None
    return IsCorrectAnsSchema.model_validate(sol_response)


@router.post("/buy_level", status_code=status.HTTP_200_OK)
async def buy_level(
    schema: BuyLevelRequest,
    request: Request,
    ups: UserProgressService = Depends(get_user_progress_service),
) -> BuyLevelSchema:
    raise_for_unauthorized(request)

    token = request.cookies["access_token"]
    jwt_repo = get_jwt_repo(request)
    data = jwt_repo.decode_jwt(token)

    try:
        bought = await ups.buy_level(data["id"], schema.lid)
    except LevelNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND) from None
    except NotEnoughExpPoints:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="not enough exp_points",
        ) from None
    except LevelNotAvailable:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="only the next unlocked level can be bought",
        ) from None
    return BuyLevelSchema.model_validate(bought)


@router.get("/levels", status_code=status.HTTP_200_OK)
async def user_levels(
    request: Request,
    rid: int | None = None,
    ups: UserProgressService = Depends(get_user_progress_service),
) -> list[UserLevelStatusSchema]:
    raise_for_unauthorized(request)

    token = request.cookies["access_token"]
    jwt_repo = get_jwt_repo(request)
    data = jwt_repo.decode_jwt(token)

    levels = await ups.get_user_levels(data["id"], rid=rid)
    return [UserLevelStatusSchema.model_validate(lv) for lv in levels]


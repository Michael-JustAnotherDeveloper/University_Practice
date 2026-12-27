from fastapi import APIRouter, Request, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import async_sessionmaker
from collections.abc import AsyncGenerator

from repos.database import ContentRepo, UserProgressRepo
from repos.cookie import JWTRepo
from services.user_progress import UserProgressService
from domain.domain import LevelSchema, IsCorrectAnsSchema, AnswerRequest
from errors.custom_errors import InvalidJWT, LevelNotFound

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
    return IsCorrectAnsSchema.model_validate(sol_response)


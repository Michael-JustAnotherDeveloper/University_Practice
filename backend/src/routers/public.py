from fastapi import APIRouter, Request, Depends
from sqlalchemy.ext.asyncio import async_sessionmaker

router = APIRouter(prefix="/api/public")


def get_session_maker(request: Request) -> async_sessionmaker:
    return request.app.state.session_maker


@router.get("/account_info")
async def get_account_info():
    pass


@router.get("/roadmap")
async def get_roadmap():
    pass


@router.get("/levels")
async def get_levels_by_roadmap():
    pass


@router.get("/check_answer")
async def check_answer():
    pass


from fastapi import APIRouter, Request, Response, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import async_sessionmaker
from collections.abc import AsyncGenerator

from repos.database import LoginRepo, UserProgressRepo, ContentRepo
from repos.cookie import JWTRepo
from domain.domain import SignInRequest, SignUpRequest, DeleteAccountRequest
from services.register import RegisterService
from services.register import SignIn, SignUp, DeleteAccount
from services.user_progress import UserProgressService
from errors.custom_errors import UserNotFound, InvalidCredentialsError, AccountConflict
from config.config import CookieConfig

router = APIRouter(prefix="/api/account")


def set_access_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="access_token",
        value=token,
        path="/",
        httponly=True,
        secure=CookieConfig.secure,
        samesite="lax",
    )


def delete_access_cookie(response: Response) -> None:
    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        secure=CookieConfig.secure,
        samesite="lax",
    )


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


async def get_register_service(request: Request) -> AsyncGenerator[RegisterService, None]:
    session_maker = get_session_maker(request)
    async with session_maker() as session:
        lr = LoginRepo(session)
        jwt_repo = get_jwt_repo(request)
        yield RegisterService(lr=lr, jwt_repo=jwt_repo)


@router.post("/signin", status_code=status.HTTP_200_OK)
async def signin(
    schema: SignInRequest,
    response: Response,
    rs: RegisterService = Depends(get_register_service),
):
    dto = SignIn(login=schema.login, password=schema.password)
    try:
        encoded_jwt = await rs.refresh(dto)
        set_access_cookie(response, encoded_jwt)
    except UserNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    except InvalidCredentialsError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return {"message": "success"}


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(
    schema: SignUpRequest,
    response: Response,
    request: Request,
):
    if schema.password != schema.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Confirm password mismatch"
        )
    if any(ch.isspace() for ch in schema.password):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="whitespaces in password",
        )
    dto = SignUp(login=schema.login, password=schema.password, age=schema.age)

    session_maker = get_session_maker(request)
    async with session_maker() as session:
        lr = LoginRepo(session)
        upr = UserProgressRepo(session)
        rs = RegisterService(lr=lr, jwt_repo=get_jwt_repo(request))
        try:
            async with lr.transaction():
                user_id, encoded_jwt = await rs.register(dto)
                await upr.unlock_first_levels(user_id)
        except AccountConflict:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="user already exists"
            ) from None
    set_access_cookie(response, encoded_jwt)
    return {"message": "success"}


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(response: Response):
    delete_access_cookie(response)
    return {"message": "success"}


@router.post("/delete_account", status_code=status.HTTP_200_OK)
async def delete_account(
    schema: DeleteAccountRequest,
    response: Response,
    rs: RegisterService = Depends(get_register_service),
):
    confirm_msg = "banana"
    if schema.confirm_msg != confirm_msg:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)
    dto = DeleteAccount(login=schema.login, password=schema.password)
    try:
        await rs.delete_account(dto)
        delete_access_cookie(response)
    except UserNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    except InvalidCredentialsError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return {"message": "success"}

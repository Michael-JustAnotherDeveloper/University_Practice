from dataclasses import dataclass

from repos.data_repo import LoginRepo
from crypto.password import hash_password, match_password
from errors.custom_errors import UserNotFound, InvalidCredentialsError, AccountConflict
from cookie.webtoken import create_update_token
from config.config import JWTConfig


@dataclass(frozen=True)
class SignIn:
    login: str
    password: str


@dataclass(frozen=True)
class SignUp(SignIn):
    age: int | None = None


@dataclass(frozen=True)
class DeleteAccount(SignIn):
    pass


class RegisterService:
    def __init__(self, lr: LoginRepo):
        self.lr = lr

    async def refresh(self, signin: SignIn) -> str:
        password_hash =  await self.lr.get_password_hash(signin.login)
        if not password_hash:
            raise UserNotFound(f"user {signin.login} not found")
        matched = match_password(signin.password, password_hash)
        if not matched:
            raise InvalidCredentialsError
        id_ = await self.lr.get_user_id(signin.login)
        data = {"id": str(id_)}
        encoded = create_update_token(JWTConfig(), data)
        return encoded

    async def register(self, signup: SignUp):
        user_id = await self.lr.get_user_id(signup.login)
        if user_id:
            raise AccountConflict(f"user {signup.login} already exists")
        hashed_password = hash_password(signup.password)
        async with self.lr.transaction():
            await self.lr.add_user(signup.login, hashed_password, signup.age)

    async def delete_account(self, da: DeleteAccount):
        password_hash =  await self.lr.get_password_hash(da.login)
        if not password_hash:
            raise UserNotFound(f"user {da.login} not found")
        matched = match_password(da.password, password_hash)
        if not matched:
            raise InvalidCredentialsError
        id_ = await self.lr.get_user_id(da.login)

        async with self.lr.transaction():
            await self.lr.delete_user(id_)



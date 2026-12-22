from dataclasses import dataclass

from repos.database import LoginRepo
from repos.cookie import JWTRepo
from crypto.password import hash_password, match_password
from errors.custom_errors import UserNotFound, InvalidCredentialsError, AccountConflict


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
    def __init__(self, lr: LoginRepo, jwt_repo: JWTRepo):
        self.lr = lr
        self.jwt_repo = jwt_repo

    async def refresh(self, signin: SignIn) -> str:
        row = await self.lr.get_user_credentials(signin.login)
        if not row:
            raise UserNotFound(f"user {signin.login} not found")
        id_, password_hash = row
        matched = match_password(signin.password, password_hash)
        if not matched:
            raise InvalidCredentialsError
        data = {"id": str(id_)}
        encoded = self.jwt_repo.create_update_token(data)
        return encoded

    async def register(self, signup: SignUp) -> tuple[int, str]:
        """registers user; caller is responsible for committing the transaction.

        returns new user.id, jwt for cookie if registration successful
        """
        user_id = await self.lr.get_user_id(signup.login)
        if user_id:
            raise AccountConflict(f"user {signup.login} already exists")
        hashed_password = hash_password(signup.password)
        new_user_id = await self.lr.add_user(signup.login, hashed_password, signup.age)
        data = {"id": str(new_user_id)}
        return new_user_id, self.jwt_repo.create_update_token(data)

    async def delete_account(self, da: DeleteAccount):
        row =  await self.lr.get_user_credentials(da.login)
        if not row:
            raise UserNotFound(f"user {da.login} not found")
        id_, password_hash = row
        matched = match_password(da.password, password_hash)
        if not matched:
            raise InvalidCredentialsError
        
        async with self.lr.transaction():
            await self.lr.delete_user(id_)



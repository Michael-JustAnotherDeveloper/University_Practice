from dataclasses import dataclass
from datetime import datetime

from repos.database import PublicUsersRepo
from errors.custom_errors import ProfileNotFound, InvalidProfileData


@dataclass(frozen=True)
class RatingDTO:
    login: str
    exp_points: int


@dataclass(frozen=True)
class UserProfileDTO:
    login: str
    exp_points: int
    created_at: datetime


class PublicProfileService:
    def __init__(self, pur: PublicUsersRepo):
        self.pur = pur

    async def get_rating(self) -> list[RatingDTO]:
        limit = 50
        res = await self.pur.users_by_exp_points(limit=limit)
        return [self.__to_rating_dto(user_data) for user_data in res]

    async def get_user_profile(self, user_id: int) -> UserProfileDTO:
        res = await self.pur.get_user_profile(user_id)
        if not res:
            return ProfileNotFound
        return self.___to_user_profile_dto(res)

    @staticmethod
    def __to_rating_dto(user_data: tuple) -> UserProfileDTO:
        if len(user_data) != 2:
            raise InvalidProfileData("Invalid user-data len")
        login, exp_points = user_data
        if not isinstance(login, str) or not isinstance(exp_points, int):
            raise InvalidProfileData("Invalid user-data data-types")
        return RatingDTO(login=login, exp_points=exp_points)

    @staticmethod
    def ___to_user_profile_dto(profile: tuple) -> UserProfileDTO:
        if profile is None:
            raise ProfileNotFound
        
        if len(profile) != 3:
            raise InvalidProfileData("Invalid profile len")
        login, exp_points, created_at = profile
        if (
            not isinstance(login, str)
            or not isinstance(exp_points, int)
            or not isinstance(created_at, datetime)
        ):
            raise InvalidProfileData("Invalid profile types")
        return UserProfileDTO(login=login, exp_points=exp_points, created_at=created_at)
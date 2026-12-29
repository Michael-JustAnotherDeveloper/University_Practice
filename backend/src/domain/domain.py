from pydantic import BaseModel, StringConstraints, Field, ConfigDict, AliasChoices
from datetime import datetime
from typing import Annotated, List

MiniStr = Annotated[str, StringConstraints(min_length=1, max_length=16, strip_whitespace=True)]

AnswerStr = Annotated[str, StringConstraints(min_length=1, max_length=512, strip_whitespace=True)]
LoginStr = Annotated[str, StringConstraints(min_length=5, max_length=32, strip_whitespace=True)]
PasswordStr = Annotated[str, StringConstraints(min_length=5, max_length=32, strip_whitespace=False)]
AgeInt = Annotated[int, Field(ge=1, le=99)]

# =====================================================
#                      request
# =====================================================

class AnswerRequest(BaseModel):
    answer: AnswerStr
    lid: int


class BuyLevelRequest(BaseModel):
    lid: int = Field(gt=0)


class SignInRequest(BaseModel):
    login: LoginStr
    password: PasswordStr


class SignUpRequest(SignInRequest):
    confirm_password: PasswordStr
    age: AgeInt | None = None


class DeleteAccountRequest(SignInRequest):
    confirm_msg: MiniStr


# =====================================================
#                     response
# =====================================================

class IsCorrectAnsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    correct_percentage: float
    is_correct: bool


class BuyLevelSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    lid: int
    beat_status: str
    exp_points: int


class LevelCardSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    rid: int
    lid: int = Field(validation_alias=AliasChoices("lid", "id"))
    level_num: int
    title: str
    cost: int
    reward: int


class LevelSchema(LevelCardSchema):
    task: str
    description: str


class UserLevelStatusSchema(LevelCardSchema):
    beat_status: str



class RoadmapCardSchema(BaseModel):
    rid: int
    name: str
    difficulty: str


class UserInfoSchema(BaseModel):
    login: str
    exp_point: int
    created_at: str


# for showing map data structure

class LevelPreviewSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    lid: int
    level_num: int
    title: str


class RoadmapPreviewSchema(BaseModel):
    name: str
    difficulty: str
    levels: List[LevelPreviewSchema]


# Articles

class ArticleCardSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    time_of_reading_minutes: int
    title: str


class ArticleSchema(ArticleCardSchema):
    presigned_url: str


# Account Profile and Rating schemas
class RatingSchema(BaseModel):
    login: str
    exp_points: int

class UserProfileSchema(BaseModel):
    login: str | None = None
    exp_points: int | None = None
    created_at: datetime | None = None
    authorized: bool = False


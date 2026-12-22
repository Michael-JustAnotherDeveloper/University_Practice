from pydantic import BaseModel, StringConstraints, Field
from typing import Annotated, List

MiniStr = Annotated[str, StringConstraints(min_length=1, max_length=16, strip_whitespace=True)]

AnswerStr = Annotated[str, StringConstraints(min_length=1, max_length=256, strip_whitespace=True)]
LoginStr = Annotated[str, StringConstraints(min_length=5, max_length=32, strip_whitespace=True)]
PasswordStr = Annotated[str, StringConstraints(min_length=5, max_length=32, strip_whitespace=False)]
AgeInt = Annotated[int, Field(ge=1, le=99)]

# =====================================================
#                      post
# =====================================================

class AnswerSchema(BaseModel):
    answer: AnswerStr
    lid: int
    level_num: int


class SignInSchema(BaseModel):
    login: LoginStr
    password: PasswordStr


class SignUpSchema(SignInSchema):
    confirm_password: PasswordStr
    age: AgeInt | None = None


class DeleteAccountSchema(SignInSchema):
    confirm_msg: MiniStr


# =====================================================
#                     response
# =====================================================

class IsCorrectAnsSchema(BaseModel):
    isCorrect: bool
    special_message: str


class LevelSchema(BaseModel):
    rid: int
    lid: int
    level_num: int
    title: str
    task: str
    description: str


class RoadmapSchema(BaseModel):
    rid: int
    name: str
    difficulty: str


class UserInfoSchema(BaseModel):
    login: str
    exp_point: int
    created_at: str


# for showing map data structure

class LevelPreviewSchema(BaseModel):
    lid: int
    level_num: int
    description: str
    title: str


class RoadmapPreviewSchema(BaseModel):
    name: str
    difficulty: str
    levels: List[LevelPreviewSchema]


# Articles

class ArticleCardSchema(BaseModel):
    id: int
    time_of_reading_minutes: int
    title: str


class ArticleSchema(ArticleCardSchema):
    presigned_url: str


from dataclasses import dataclass
from ml.onnx_model import predict

from repos.database import UserProgressRepo, ContentRepo
from errors.custom_errors import LevelNotFound


@dataclass(frozen=True)
class LevelDTO:
    id: int
    rid: int
    level_num: int
    title: str
    task: str
    description: str


@dataclass
class SolutionResponse:
    correct_percentage: float  # 0.0 -> 100.0
    is_correct: bool  # for example: True, if percentage > 30.0


class UserProgressService:
    def __init__(self, upr: UserProgressRepo, cr: ContentRepo):
        self.upr = upr
        self.cr = cr

    async def get_level(self, level_id: int) -> LevelDTO:
        level = await self.cr.get_level(level_id)
        if not level:
            raise LevelNotFound
        return LevelDTO(
            id=level.id,
            rid=level.rid,
            level_num=level.level_num,
            title=level.title,
            task=level.task,
            description=level.description,
        )

    async def check_solution(
        self, user_id: int, level_id: int, user_answer: str
    ) -> SolutionResponse:
        level = await self.cr.get_level(level_id)
        if not level:
            raise LevelNotFound
        prediction = predict(level.target, user_answer)
        correct_percentage = prediction["probability"] * 100
        if prediction["label"] == 0:
            return SolutionResponse(
                correct_percentage=correct_percentage, is_correct=False
            )

        async with self.upr.transaction():
            await self.upr.unlock_next_level(user_id=user_id, level_id=level.id)
        return SolutionResponse(correct_percentage=correct_percentage, is_correct=True)

    async def unlock_first_levels(self, user_id: int):
        async with self.upr.transaction():
            await self.upr.unlock_first_levels(user_id)
    

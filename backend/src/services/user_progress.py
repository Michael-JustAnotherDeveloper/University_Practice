from dataclasses import dataclass
from typing import Any
from ml.classifier import predict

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
        
        text = f"{level_id} {user_answer}"
        prediction = predict(text)
        resp = self.analyze_model_predict(prediction, level.id)
        if resp.is_correct:
            return resp

        async with self.upr.transaction():
            await self.upr.unlock_next_level(user_id=user_id, level_id=level.id)
        return resp

    async def unlock_first_levels(self, user_id: int):
        async with self.upr.transaction():
            await self.upr.unlock_first_levels(user_id)

    @staticmethod
    def analyze_model_predict(prediction: dict[str, Any], expected_label: int) -> SolutionResponse:
        label = prediction.get("label")
        confidence = prediction.get("confidence")
        if label is None or confidence is None:
            raise ValueError("Invalid prediction document")
        if not isinstance(label, int) or not isinstance(confidence, float):
            raise ValueError(f"Invalid prediction types in document: label - {type(label)}, confidence - {type(confidence)}")
        print(label, expected_label)
        if label == expected_label and confidence > 0.09:
            return SolutionResponse(is_correct=True, correct_percentage=int(confidence*100))
        return SolutionResponse(is_correct=False, correct_percentage=int(confidence*100))
    
